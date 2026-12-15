"""Read a store without migrating it: a fresh read-only operation over a prepared store."""

from __future__ import annotations

from pathlib import Path

from sldb.api.stores.store_discovery import _find_default_store, _resolve_store_arg
from sldb.api.stores.store_location import StoreLocation
from sldb.core.exceptions import SLDBStoreNotFoundError, SLDBStoreNotPreparedError
from sldb.store.documents_hash import new_operation as new_documents_hash_operation
from sldb.store.layout import project_root
from sldb.store.layout import store_exists as _layout_store_exists
from sldb.store.model_origin import add_owner_import_roots
from sldb.store.runtime_cache_signature import new_operation

NOT_PREPARED = "store not prepared: run `sldb stores update`"
NOT_FOUND = "store not found"


def store_exists(store: str | Path) -> bool:
    """True when the path is a declared store, without requiring its built index.

    Args:
        store: The store's `.sldb` directory.
    """
    return _layout_store_exists(Path(store))


def store_is_prepared(store: Path) -> bool:
    """True when the store exists and its layout is already canonical (nothing to migrate).

    Args:
        store: The store's `.sldb` directory.
    """
    store_path = Path(store)
    from sldb.store.io import index_db

    return _layout_store_exists(store_path) and index_db.is_built(store_path)


def unprepare_store(store: str | Path | None = None) -> StoreLocation:
    """Leave a store unprepared: delete its derived index, keeping its sources.

    The inverse of preparing a store (`store_is_prepared`): afterwards the store
    still exists (`store_exists`) but has no built index, so the next `open_store`
    rebuilds it from `store.yaml` and the Markdown. Nothing versioned is touched.
    Idempotent on an already unprepared store.

    Args:
        store: A `.sldb` directory path, the alias of a linked store, or None/"" to discover
            the nearest project store (no global fallback: this writes).

    Returns:
        The resolved store directory and its project root.

    Raises:
        SLDBStoreNotFoundError: "store not found: <path>" when no store is there.
    """
    from sldb.store.io import index_db

    store_path = _resolve_store_arg(str(store)) if store else _find_default_store("default")
    if not _layout_store_exists(store_path) and not index_db.db_path_of(store_path).is_file():
        raise SLDBStoreNotFoundError(f"{NOT_FOUND}: {store_path}")
    index_db.unprepare(store_path)
    _forget_operation_caches(store_path)
    return StoreLocation(store_path=store_path, project_root=project_root(store_path))


def read_store(store: str | Path | None = None) -> StoreLocation:
    """Resolve a store and start a new read-only operation over it, never writing to disk.

    Unlike `open_store`, the layout is never migrated: a reader (a GET) must not rewrite the
    store it reads. Each call starts a new operation, so documents added or removed by another
    process since the previous call are seen.

    Args:
        store: A `.sldb` directory path, the alias of a linked store, or None/"" to discover
            the nearest project store (falling back to the global store, as `mode="readonly"`).

    Returns:
        The resolved store directory and its project root.

    Raises:
        SLDBStoreNotFoundError: "store not found: <path>" when no store can be found or its
            directory does not exist, and SLDBStoreNotPreparedError: "store not prepared:
            run `sldb stores update` (<path>)" when the store exists but has no index or its
            layout is not canonical. Both are `SLDBStoreError` subclasses.
    """
    store_path = _resolve_store_arg(str(store)) if store else _find_default_store("readonly")
    root = project_root(store_path)
    if not Path(store_path).is_dir():
        raise SLDBStoreNotFoundError(f"{NOT_FOUND}: {store_path}")
    if not store_is_prepared(store_path):
        raise SLDBStoreNotPreparedError(f"{NOT_PREPARED} ({store_path})")
    add_owner_import_roots(store_path)  # inherited models import from their owner
    new_operation(store_path)
    new_documents_hash_operation(store_path)
    return StoreLocation(store_path=store_path, project_root=root)


def _forget_operation_caches(store_path: Path) -> None:
    """Drop the shard cache and start a new operation: nothing read before survives."""
    from sldb.store.io.shards import invalidate_shard_cache

    invalidate_shard_cache()
    new_operation(store_path)
    new_documents_hash_operation(store_path)
