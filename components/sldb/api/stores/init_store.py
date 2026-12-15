"""Create a new, empty store in a project directory."""

from __future__ import annotations

import shutil
from pathlib import Path

from sldb.api.stores.gitignore_lines import ensure_cache_ignored
from sldb.api.stores.store_location import StoreLocation
from sldb.api.stores.store_skeleton import register_in_global_catalog, write_empty_store
from sldb.core.exceptions import SLDBStoreError
from sldb.store.layout import store_exists


def init_store(path: str | Path = ".", force: bool = False) -> StoreLocation:
    """Create `<path>/.sldb`, ignore `<path>/.sldb_cache/` and register the store in the global catalog.

    The root `.gitignore` gets the lines `.sldb_cache/` and `.sldb/core/` unless a line already
    says each; nothing else in that file is touched. An empty `.sldb/store.yaml` is written:
    the versioned source the derived index is built from, kept current by `declaration_sync`.

    Args:
        path: The project root that will hold the `.sldb` directory.
        force: Delete an existing store there and create it again, empty.

    Returns:
        The new store's `.sldb` directory and project root.

    Raises:
        SLDBStoreError: When a store already exists at `path` and `force` is False, or the
            store cannot be written there (`StoreInitError`; nothing is left behind).
    """
    root = Path(path).resolve()
    store_path = root / ".sldb"
    if store_exists(store_path):
        _replace_existing(store_path, force)
    _write_or_undo(store_path)
    _declare_empty(store_path)
    ensure_cache_ignored(root / ".gitignore")
    register_in_global_catalog(store_path)
    return StoreLocation(store_path=store_path, project_root=root)


def _replace_existing(store_path: Path, force: bool) -> None:
    """Delete an existing store when forced; refuse otherwise."""
    if not force:
        raise SLDBStoreError(f"Store already exists at {store_path}. Use --force to reinitialize.")
    shutil.rmtree(store_path)


class StoreInitError(SLDBStoreError):
    """The store could not be written; `precondition` when the place itself refused it
    (permissions, a file in the way), not a failure half-way through."""

    def __init__(self, message: str, precondition: bool):
        super().__init__(message)
        self.precondition = precondition


def _write_or_undo(store_path: Path) -> None:
    """Write the empty store, or remove what was written and say why: a failed init used to
    leave a partial `.sldb/` and a bare `Unexpected: [Errno 13]` (deskops, inbox 20260614-000000)."""
    existed = store_path.exists()
    try:
        write_empty_store(store_path)
    except OSError as exc:
        if not existed:
            shutil.rmtree(store_path, ignore_errors=True)
        precondition = isinstance(exc, (PermissionError, FileExistsError, NotADirectoryError))
        raise StoreInitError(f"Cannot create the store at {store_path}: {exc.strerror or exc}. Check that {store_path.parent} exists and is writable.", precondition) from exc


def _declare_empty(store_path: Path) -> None:
    """An empty declaration, unless one is there already (`--force` keeps the owner's)."""
    from sldb.api.stores.store_declaration import StoreDeclaration, declaration_path, save_declaration

    if not declaration_path(store_path).is_file():
        save_declaration(store_path, StoreDeclaration())
