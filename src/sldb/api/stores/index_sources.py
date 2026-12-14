"""What `index_build` writes the index from: the declaration, or the roster of a store from
before SQLite that has none (its YAML index, read for names and paths, never for a hash)."""

from __future__ import annotations

from typing import Any

from pathlib import Path

from sldb.store.io import index_db, load_store_index, save_models_index, save_store_index
from sldb.store.io.shards import save_document_shard
from sldb.store.io.utils import yaml_load
from sldb.store.layout import documents_index_relpath, documents_shard_path, models_index_relpath, sections_index_relpath
from sldb.store.models import DocumentEntry, ModelsIndex


def _applied_declaration(store_path: Path, root: Path) -> Any:
    """The store's declaration, its links, models and predicates applied as `stores build` does."""
    from sldb.api.stores.apply_declaration import apply_links
    from sldb.api.stores.apply_declared_models import apply_models
    from sldb.api.stores.apply_declared_predicates import apply_predicates
    from sldb.api.stores.store_declaration import load_declaration

    declaration = load_declaration(store_path)
    apply_links(store_path, root, declaration)
    apply_models(store_path, root, declaration)
    apply_predicates(store_path, declaration)
    return declaration


def from_declaration(store_path: Path, root: Path, _legacy=None) -> None:
    """Links, models and predicates as `stores build` applies them; then a row per declared file."""
    from sldb.api.stores.declared_files import declared_files
    from sldb.api.stores.include_resolution import store_bases

    declaration = _applied_declaration(store_path, root)
    registered = {m.name for m in load_store_index(store_path).models}
    files = declared_files(root, declaration, store_bases(store_path))
    _write_rows(store_path, [(m, p, n) for m, p, n in files if m in registered and (root / p).is_file()])


def from_legacy_roster(store_path: Path, root: Path, legacy) -> None:
    """A store with no declaration: its registry and roster from the YAML index, no hash kept."""
    entries = [e.model_copy(update={"models_index": models_index_relpath(store_path, e.name)}) for e in legacy.models]
    index = load_store_index(store_path)
    save_store_index(store_path, index.model_copy(update={"stores": legacy.stores, "models": entries, "predicates": legacy.predicates or index.predicates}))
    for old, entry in zip(legacy.models, entries):
        save_models_index(root / entry.models_index, _legacy_model_node(store_path, root, old))
    _write_rows(store_path, [(e.name, path, name) for e in entries for path, name in _legacy_roster(store_path, e.name)])


def _legacy_roster(store_path: Path, model: str) -> list[tuple[str, str]]:
    """(path, name) of a model's documents in an old YAML index: one file per document
    (`core/documents/<M>/`), or one file per model (`core/documents/<M>.yaml`, `documents/<M>.yaml`)."""
    shards = sorted((store_path / "core" / "documents" / model).glob("*.yaml"))
    entries = [yaml_load(p.read_text(encoding="utf-8")) or {} for p in shards]
    for single in (store_path / "core" / "documents" / f"{model}.yaml", store_path / "documents" / f"{model}.yaml"):
        entries += (yaml_load(single.read_text(encoding="utf-8")) or {}).get("documents", []) if single.is_file() else []
    return [(e["path"], e["name"]) for e in entries if isinstance(e, dict) and e.get("name") and e.get("path")]


def _legacy_model_node(store_path: Path, root: Path, entry) -> ModelsIndex:
    from sldb.store.io.models_index import ModelsIndexIO

    try:
        node = ModelsIndexIO.load(root / entry.models_index)
    except Exception:
        node = ModelsIndex(name=entry.name, model_ref=entry.model_ref, path=entry.path, documents_index="")
    paths = {"documents_index": documents_index_relpath(store_path, entry.name), "sections_index": sections_index_relpath(store_path, entry.name)}
    return node.model_copy(update={**paths, "roster_hash": "", "model_hash": "", "documents_count": 0})


def _write_rows(store_path: Path, rows: list[tuple[str, str, str]]) -> None:
    from sldb.store import documents_hash

    with index_db.db_of(store_path, create=True).transaction():
        for model, path, name in rows:
            save_document_shard(documents_shard_path(store_path, model, name), DocumentEntry(name=name, path=path))
    documents_hash.new_operation(None)
