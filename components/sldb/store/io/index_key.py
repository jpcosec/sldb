"""Which row of the SQLite index a legacy YAML path names (`sldb.store.io.index_db`)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from sldb.store.io.index_schema import db_path_of
from sldb.store.layout import CACHE_DIR_NAME
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

_CORE_KINDS = {"store_index.yaml": "store_index", "models": "models", "documents": "documents"}


@dataclass(frozen=True)
class Key:
    """Where a record lives: the database file, the scope (store name, or '' for the shared
    cache), the kind and the (model, name) inside it."""

    db_path: Path
    scope: str
    kind: str
    model: str = ""
    name: str = ""


def _store_of_cache(cache: Path) -> Path:
    """The store whose database holds the records of a cache directory: `.sldb` beside it, or the
    one other store directory beside it (a store named `.sldb_custom` caches in `.sldb_cache`)."""
    default = cache.parent / ".sldb"
    if default.is_dir():
        return default
    others = sorted(p for p in cache.parent.glob(".sldb*") if p.is_dir() and p.name != CACHE_DIR_NAME)
    return others[0] if others else default


_CORE_KEYS = register_process_cache("store.io.index_key._CORE_KEYS", BoundedCache(max_entries=4096))


def key_of(path: Path) -> Key | None:
    """The record a legacy index path names, or None when it names none of them. A path under
    a store's `core/` names the same row whatever is on disk, so its key is computed once."""
    known = _CORE_KEYS.get(str(path), _CORE_KEYS)
    if known is not _CORE_KEYS:
        return known
    key = _key_of(path)
    if key is not None and key.scope:
        _CORE_KEYS[str(path)] = key
    return key


def _key_of(path: Path) -> Key | None:
    parts = Path(path).parts
    for i in range(len(parts) - 1, -1, -1):
        if parts[i] == CACHE_DIR_NAME:
            return _cache_key(Path(*parts[: i + 1]), parts[i + 1:])
        if parts[i] == "core" and i + 1 < len(parts) and parts[i + 1] in _CORE_KINDS:
            return _core_key(Path(*parts[:i]), parts[i + 1:])
    return None


def _stem(part: str) -> str:
    return part[: -len(".yaml")] if part.endswith(".yaml") else part


def _cache_key(cache: Path, rest: tuple[str, ...]) -> Key | None:
    db_path = db_path_of(_store_of_cache(cache))
    if len(rest) == 1:
        kind = {"edges.yaml": "edges_store", "semantic_dag.yaml": "semantic_dag"}.get(rest[0])
        return Key(db_path, "", kind) if kind else None
    if len(rest) == 2 and rest[0] == "edges":
        return Key(db_path, "", "edges_model", _stem(rest[1]))
    if len(rest) == 3 and rest[0] in ("edges", "sections", "semantic"):
        return Key(db_path, "", rest[0], rest[1], _stem(rest[2]))
    return None


#: (kind under `core/`, parts after it) -> (record kind, how many parts name model and name)
_CORE_SHAPES = {("store_index", 1): "store_index", ("models", 2): "models", ("documents", 3): "documents", ("documents", 2): "documents_dir"}


def _core_key(store: Path, rest: tuple[str, ...]) -> Key | None:
    kind = _CORE_SHAPES.get((_CORE_KINDS[rest[0]], len(rest)))
    if kind is None:
        return None
    names = [_stem(part) for part in rest[1:]] if kind != "documents" else [rest[1], _stem(rest[2])]
    return Key(db_path_of(store), store.name, kind, *names)
