"""`.sldb/store.yaml`: what a store declares, the part of it that is source and lives in git.

Everything else in `.sldb/core/` (the store index, the model and document indexes) is derived
from this file, the tracked Markdown and the models' Python classes, and `sldb stores build`
regenerates it (docs/architecture/derived-store-boundary.md). `.sldb/` is versioned whole so
that git holds the tree's past; what is only a cache lives in `.sldb_cache/`, ignored.
"""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any

import copy

import yaml
from pydantic import AfterValidator, BaseModel, Field, SerializerFunctionWrapHandler, field_validator, model_serializer

from sldb.stores.seed import Seed
from sldb.stores.tag_namespace import TagNamespace, unique_namespaces
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

DECLARATION_FILE = "store.yaml"
ADMITTED_GRAPH_BACKENDS = ("networkx", "oxigraph")
SCAFFOLD_KEYS = ("folders", "seeds")
OPTIONAL_KEYS = (*SCAFFOLD_KEYS, "project_graph", "tag_models", "tag_namespaces", "code_root", "cors_origins")


class StoreDeclaration(BaseModel):
    """Models registered, links to other stores, predicates, and which file is tracked how."""

    version: int = Field(default=1, description="Declaration format version.")
    links: list[dict[str, str]] = Field(default_factory=list, description="`{name, path}` of each linked store; paths relative to the project.")
    models: list[dict[str, Any]] = Field(default_factory=list, description="`{name, model_ref}` plus `path` (a local model's source) or `origin` (the link alias it is inherited from), and `canonical` when true.")
    predicates: dict[str, dict[str, str]] = Field(default_factory=dict, description="Predicate name -> `{axis, description}`.")
    generate: list[dict[str, Any]] = Field(default_factory=list, description="Generators run before tracking, e.g. `{command: selfdoc python-sync, args: [...]}`.")
    derived: list[str] = Field(default_factory=list, description="Project paths (directory prefixes) the generators write: derived, so not versioned and left out of a rebuild check's copy. `.sldb/core/` and `.sldb_cache/` always are.")
    include: list[dict[str, Any]] = Field(default_factory=list, description="`{model, glob, name_prefix?}` (each match tracked under its file stem, after the prefix) or `{model, paths: [path | {path, name}]}`.")
    graph_backend: str = Field(default="networkx", description="Graph analysis backend (`networkx` or `oxigraph`, docs/architecture/graph-backend.md).")
    policy: dict[str, dict[str, str]] = Field(default_factory=dict, description="Model name (or `*`) -> finding code -> `ignore | allow | alert | error | reindex | hook: <command>` (docs/architecture/provenance.md §5).")
    folders: list[str] = Field(default_factory=list, description="Directories `stores scaffold` creates, relative to the project root (docs/architecture/store-declaration.md).")
    seeds: list[Seed] = Field(default_factory=list, description="Files `stores scaffold` writes from a declared source: `{path, mode, text | file | document, track}`.")
    project_graph: dict[str, Any] | None = Field(default=None, description="The project's graph configuration as data (`sldb.api.ProjectGraphConfig.from_mapping`; docs/architecture/project-graph.md), read by `sldb.api.project_graph`.")
    tag_models: list[str] = Field(default_factory=list, description="Models whose documents (and their descendants' by `base_models`) the `tag_namespaces` family checks; empty means every document (docs/architecture/tags.md).")
    tag_namespaces: Annotated[list[TagNamespace], AfterValidator(unique_namespaces)] = Field(default_factory=list, description="The tag namespaces the store declares (`{name, hierarchical, folder_axis, anchored_by}`, names unique); a store that declares any checks every namespaced tag it writes (docs/architecture/tags.md).")
    cors_origins: list[str] = Field(default_factory=list, description="Origins `sldb serve` admits CORS for (also `--cors-origin`); empty admits none. See `sldb serve --help`.")
    code_root: str | None = Field(default=None, description="Directory `code:` anchor references resolve against, relative to the project root (the store's parent) or absolute; absent means the project root itself, so a store inside a subfolder reaches code outside it with e.g. `../..` (docs/architecture/code-anchoring.md). Only `code:` refs move; text refs stay project-relative.")

    @field_validator("project_graph")
    @classmethod
    def _project_graph_loads(cls, value: dict[str, Any] | None) -> dict[str, Any] | None:
        """An unknown key or a value that is not data is refused naming its path (`project_graph.surfaces[0].x`)."""
        from sldb.stores.project_graph.project_graph_config_mapping import config_from_mapping

        if value is not None:
            config_from_mapping(value, "project_graph")
        return value

    @model_serializer(mode="wrap")
    def _without_empty_optional_keys(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        """A declaration without folders, seeds, project_graph, tag_models, tag_namespaces or code_root dumps as before they existed; a seed dumps only the keys it was written with (a namespace does the same on its own)."""
        dumped = handler(self)
        for key in OPTIONAL_KEYS:
            if not dumped.get(key):
                dumped.pop(key, None)
        if dumped.get("seeds"):
            dumped["seeds"] = [{k: v for k, v in seed.items() if v is not None} for seed in dumped["seeds"]]
        return dumped


def declaration_path(store_path: Path) -> Path:
    """Where a store's declaration lives."""
    return Path(store_path) / DECLARATION_FILE


def load_declaration(store_path: Path) -> StoreDeclaration:
    """The store's declaration; a missing file is an error, not an empty store."""
    path = declaration_path(store_path)
    if not path.is_file(): raise FileNotFoundError(f"{path} does not exist: run `sldb stores declare --write` first")
    definition = _definition(path)
    if definition.get("graph_backend", "networkx") not in ADMITTED_GRAPH_BACKENDS: raise ValueError(f'graph_backend {definition["graph_backend"]} no admitido; admitidos: ["networkx", "oxigraph"]')  # a backend this phase cannot run
    return StoreDeclaration.model_validate(definition)


_READ = register_process_cache("stores.store_declaration._READ", BoundedCache(max_entries=64))


def _definition(path: Path) -> dict:
    """The file's YAML, parsed once per file state (inode, mtime, size): every operation reads the
    declaration several times. A copy is handed out, so a caller editing it edits only its own."""
    st = path.stat()
    state = (st.st_ino, st.st_mtime_ns, st.st_size)
    hit = _READ.get(str(path))
    if hit is None or hit[0] != state:
        text = path.read_text(encoding="utf-8")
        hit = _READ[str(path)] = (state, yaml.load(text, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)) or {})  # safe_load with libyaml when present
    return copy.deepcopy(hit[1])


def save_declaration(store_path: Path, declaration: StoreDeclaration) -> Path:
    """Write the declaration in a stable, reviewable order."""
    path = declaration_path(store_path)
    dumper = getattr(yaml, "CSafeDumper", yaml.SafeDumper)  # libyaml when present: the same bytes, ~10x faster on a desk's declaration
    path.write_text(yaml.dump(declaration.model_dump(), Dumper=dumper, sort_keys=False, allow_unicode=True, width=100), encoding="utf-8")
    return path


