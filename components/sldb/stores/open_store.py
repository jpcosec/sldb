"""Open a store: resolve where it lives and start a fresh sldb operation over it."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from sldb.stores.store_discovery import _find_default_store, _resolve_store_arg
from sldb.stores.store_location import StoreLocation, building_location
from sldb.store.documents_hash import new_operation as new_documents_hash_operation
from sldb.store.layout import project_root, store_exists
from sldb.store.model_origin import add_owner_import_roots
from sldb.store.runtime_cache_signature import new_operation


def open_store(store: str | Path | None = None, mode: str = "default") -> StoreLocation:
    """Resolve a store argument and start a new operation over that store.

    Every library operation opens its store this way, exactly as each sldb CLI command
    does: the layout is migrated if needed and the per-operation document re-check
    (PLAN 15 capa 6) is scheduled.

    Args:
        store: A `.sldb` directory path, the alias of a linked store, or None/"" to
            discover the nearest project store from the working directory.
        mode: "readonly" lets discovery fall back to the global store with a warning;
            any other value refuses that fallback.

    Returns:
        The resolved store directory and its project root.

    Raises:
        SLDBStoreError: When no store is given and none can be discovered.
    """
    # the store being built in this process: reuse its location, without resolving it again
    # or probing the index the build is writing (its hooks would start the build over)
    building = building_location(store) if store else None
    if building is not None:  # the per-operation cache resets still run: they touch no index
        return _new_operation(building)
    store_path = _resolve_store_arg(str(store)) if store else _find_default_store(mode)
    root = project_root(store_path)
    if store_exists(store_path):
        _prepare(store_path, root)
    return _new_operation(StoreLocation(store_path=store_path, project_root=root))


#: What runs on every open of an existing store, `(store_path, project_root) -> None`, in order.
#: The index's build (`index_build`) and its stale sweep (`stale_refresh`) register themselves
#: here (imported at the bottom of this module, once the lists exist): a process that enters
#: through a brick submodule without passing `sldb.api` must open stores the same way.
BEFORE_OPEN: list[Callable[[Path, Path], object]] = []
AFTER_OPEN: list[Callable[[Path, Path], object]] = []


def _run(hooks: list[Callable[[Path, Path], object]], store_path: Path, root: Path) -> None:
    for hook in hooks:
        hook(store_path, root)


def _prepare(store_path: Path, root: Path) -> None:
    """The opening hooks of an existing store, in order."""
    _run(BEFORE_OPEN, store_path, root)  # the SQLite index, built from the sources when absent
    add_owner_import_roots(store_path)  # inherited models import from their owner
    _run(AFTER_OPEN, store_path, root)  # files edited behind sldb's back, re-indexed


def _new_operation(location: StoreLocation) -> StoreLocation:
    """Start a new operation over `location` (the per-operation caches reset) and return it."""
    new_operation(location.store_path)
    new_documents_hash_operation(location.store_path)
    return location


from sldb.stores import stale_refresh as _stale_refresh  # noqa: E402,F401  registers the index build and the stale sweep above
