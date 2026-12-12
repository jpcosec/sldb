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

from sldb.api.stores.seed import Seed
from sldb.api.stores.tag_namespace import TagNamespace, unique_namespaces

DECLARATION_FILE = "store.yaml"
SCAFFOLD_KEYS = ("folders", "seeds")
OPTIONAL_KEYS = (*SCAFFOLD_KEYS, "project_graph", "tag_models", "tag_namespaces")


class StoreDeclaration(BaseModel):
    """Models registered, links to other stores, predicates, and which file is tracked how."""

    version: int = Field(default=1, description="Declaration format version.")
    links: list[dict[str, str]] = Field(default_factory=list, description="`{name, path}` of each linked store; paths relative to the project.")
    models: list[dict[str, Any]] = Field(default_factory=list, description="`{name, model_ref}` plus `path` (a local model's source) or `origin` (the link alias it is inherited from), and `canonical` when true.")
    predicates: dict[str, dict[str, str]] = Field(default_factory=dict, description="Predicate name -> `{axis, description}`.")
    generate: list[dict[str, Any]] = Field(default_factory=list, description="Generators run before tracking, e.g. `{command: selfdoc python-sync, args: [...]}`.")
    derived: list[str] = Field(default_factory=list, description="Project paths (directory prefixes) the generators write: derived, so not versioned and left out of a rebuild check's copy. `.sldb/core/` and `.sldb_cache/` always are.")
    include: list[dict[str, Any]] = Field(default_factory=list, description="`{model, glob, name_prefix?}` (each match tracked under its file stem, after the prefix) or `{model, paths: [path | {path, name}]}`.")
    graph_backend: str = Field(default="networkx", description="Graph analysis backend; only `networkx` is admitted in this phase (docs/architecture/graph-backend.md).")
    policy: dict[str, dict[str, str]] = Field(default_factory=dict, description="Model name (or `*`) -> finding code -> `ignore | allow | alert | error | reindex | hook: <command>` (docs/architecture/provenance.md §5).")
    folders: list[str] = Field(default_factory=list, description="Directories `stores scaffold` creates, relative to the project root (docs/architecture/store-declaration.md).")
    seeds: list[Seed] = Field(default_factory=list, description="Files `stores scaffold` writes from a declared source: `{path, mode, text | file | document, track}`.")
    project_graph: dict[str, Any] | None = Field(default=None, description="The project's graph configuration as data (`sldb.api.ProjectGraphConfig.from_mapping`; docs/architecture/project-graph.md), read by `sldb.api.project_graph`.")
    tag_models: list[str] = Field(default_factory=list, description="Models whose documents (and their descendants' by `base_models`) the `tag_namespaces` family checks; empty means every document (docs/architecture/tags.md).")
    tag_namespaces: Annotated[list[TagNamespace], AfterValidator(unique_namespaces)] = Field(default_factory=list, description="The tag namespaces the store declares (`{name, hierarchical, folder_axis, anchored_by}`, names unique); a store that declares any checks every namespaced tag it writes (docs/architecture/tags.md).")

    @field_validator("project_graph")
    @classmethod
    def _project_graph_loads(cls, value: dict[str, Any] | None) -> dict[str, Any] | None:
        """An unknown key or a value that is not data is refused naming its path (`project_graph.surfaces[0].x`)."""
        from sldb.api.edges.project_graph.project_graph_config_mapping import config_from_mapping

        if value is not None:
            config_from_mapping(value, "project_graph")
        return value

    @model_serializer(mode="wrap")
    def _without_empty_optional_keys(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        """A declaration without folders, seeds, project_graph, tag_models or tag_namespaces dumps as before they existed; a seed dumps only the keys it was written with (a namespace does the same on its own)."""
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
    if not path.is_file():
        raise FileNotFoundError(f"{path} does not exist: run `sldb stores declare --write` first")
    definition = _definition(path)
    if definition.get("graph_backend", "networkx") != "networkx":  # a backend this phase cannot run
        raise ValueError(f'graph_backend {definition["graph_backend"]} no admitido; admitidos: ["networkx"]')
    return StoreDeclaration.model_validate(definition)


_READ: dict[str, tuple[tuple[int, int, int], dict]] = {}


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


def declared_graph_backend(store_path: str | Path | None = None) -> str:
    """The store's `graph_backend`, or `networkx` when it has no declaration or no key."""
    if store_path is None:
        return "networkx"
    path = Path(store_path)
    path = path / ".sldb" if path.name != ".sldb" and (path / ".sldb").is_dir() else path
    if not declaration_path(path).is_file():
        return "networkx"
    return load_declaration(path).graph_backend


def undeclare_model(store_path: Path, model_name: str) -> bool:
    """Drop `model_name` from the declaration's `models`, leaving the rest of the file untouched.

    Only the entry's own lines go (located through the YAML node marks, so key order, quoting
    and flow entries inside a block list do not matter); every other byte -- comments, blank
    lines, the formatting of the remaining entries -- stays as authored. A flow-style `models`
    list, which `save_declaration` never writes, has no lines of its own to spare, so it falls
    back to filtering the model and saving the declaration. Returns False when the store has
    no declaration or the model was not declared in it.
    """
    path = declaration_path(store_path)
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    document = yaml.compose(text, Loader=loader)
    if not isinstance(document, yaml.MappingNode):
        return False
    position, models = next(
        ((i, value) for i, (key, value) in enumerate(document.value)
         if isinstance(key, yaml.ScalarNode) and key.value == "models"),
        (None, None),
    )
    if not isinstance(models, yaml.SequenceNode):
        return False
    matches = [item for item in models.value if isinstance(item, yaml.MappingNode) and _declared_model_name(item) == model_name]
    if not matches:
        return False
    if models.flow_style:
        declaration = load_declaration(store_path)
        declaration.models = [m for m in declaration.models if m.get("name") != model_name]
        save_declaration(store_path, declaration)
        return True
    lines = text.splitlines(keepends=True)
    section_end = document.value[position + 1][0].start_mark.line if position + 1 < len(document.value) else len(lines)
    spans = _model_entry_spans(lines, models.value, matches, section_end)
    kept = [line for i, line in enumerate(lines) if not any(start <= i < end for start, end in spans)]
    path.write_text("".join(kept), encoding="utf-8")
    return True


def _declared_model_name(item: yaml.MappingNode) -> str | None:
    return next((value.value for key, value in item.value
                 if isinstance(key, yaml.ScalarNode) and key.value == "name" and isinstance(value, yaml.ScalarNode)), None)


def _model_entry_spans(lines: list[str], items: list, matches: list, section_end: int) -> list[tuple[int, int]]:
    """The `[start, end)` line span of each matched entry: from its `-` (the line above when the
    dash stands alone) to its last scalar, capped at the next entry or the end of `models`
    (a trailing block scalar's end mark can point at the next entry's first line)."""
    starts = [_entry_start(lines, item) for item in items]
    spans = []
    for item in matches:
        index = items.index(item)
        end = min(_last_line(item) + 1, starts[index + 1] if index + 1 < len(starts) else section_end)
        spans.append((starts[index], max(end, starts[index] + 1)))
    return spans


def _entry_start(lines: list[str], item) -> int:
    start = item.start_mark.line
    if start > 0 and lines[start - 1].split("#", 1)[0].strip() == "-":
        return start - 1
    return start


def _last_line(node) -> int:
    """The last line a node of the entry touches: every descendant's start, and a scalar's end."""
    last = node.start_mark.line
    if isinstance(node, yaml.ScalarNode):
        last = max(last, node.end_mark.line)
    elif isinstance(node, yaml.MappingNode):
        for key, value in node.value:
            last = max(last, _last_line(key), _last_line(value))
    elif isinstance(node, yaml.SequenceNode):
        for child in node.value:
            last = max(last, _last_line(child))
    return last


def save_declaration(store_path: Path, declaration: StoreDeclaration) -> Path:
    """Write the declaration in a stable, reviewable order."""
    path = declaration_path(store_path)
    dumper = getattr(yaml, "CSafeDumper", yaml.SafeDumper)  # libyaml when present: the same bytes, ~10x faster on a desk's declaration
    path.write_text(yaml.dump(declaration.model_dump(), Dumper=dumper, sort_keys=False, allow_unicode=True, width=100), encoding="utf-8")
    return path


def declared_store(store_arg: str | None) -> tuple[Path, Path]:
    """`(store, project root)` of the store a build targets: `--store` (a `.sldb` directory or its project)
    or the nearest ancestor holding `.sldb/store.yaml` (a store only declared has no index for the usual discovery)."""
    if store_arg:
        store = Path(store_arg).resolve()
        store = store if store.name == ".sldb" else store / ".sldb"
        return store, store.parent
    for folder in (Path.cwd().resolve(), *Path.cwd().resolve().parents):
        if declaration_path(folder / ".sldb").is_file():
            return folder / ".sldb", folder
    raise FileNotFoundError(f"No .sldb/{DECLARATION_FILE} here or above {Path.cwd()}")
