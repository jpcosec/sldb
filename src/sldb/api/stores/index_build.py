"""Build a store's SQLite index from its sources when it has none (`sldb.store.io.index_db`).

The sources are `.sldb/store.yaml` (links, models, predicates, the include rules) and the
Markdown it names. A store from before the SQLite index (YAML under `.sldb/core/`) gets its
index this way on the first open: those files are not read for any hash, because git merges
and hand fixes left them unreliable. Only a store with no declaration reads its model
registry and its document roster (names and paths) from them, and rehashes every document.

The build writes every document row first, with no hashes, and then runs one
`update_store_indexes`: one extraction per document and one rebuild of the derived indexes,
not one per tracked file as `build_store` does when it tracks them one by one.
"""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from sldb.api.stores.index_sources import from_declaration, from_legacy_roster
from sldb.api.stores.store_location import StoreLocation, register_building_location, unregister_building_location
from sldb.store.io import index_db
from sldb.store.layout import legacy_store_index_path, store_index_path

_BUILDING: set[str] = set()


def ensure_index(store_path: Path, root: Path) -> bool:
    """Build the index of a store that has none; True when it built one. Under the store lock,
    asked again inside: two processes opening a fresh clone at once build it once (each
    dropping and refilling what the other was writing left an index with no models)."""
    from sldb.store.io import store_lock

    if str(Path(store_path).resolve()) in _BUILDING or index_db.is_built(store_path):
        return False
    with store_lock(store_path, wait=True):
        if index_db.is_built(store_path):
            return False
        build_index(store_path, root)
    return True


@contextmanager
def building(store_path: Path) -> Iterator[None]:
    """While the block runs, opening the store builds nothing (the block is the build); the
    index counts as built when it ends without raising."""
    if str(Path(store_path).resolve()) in _BUILDING:  # a nested build: the outer one marks and forgets
        yield
        return
    _start_building(store_path)
    try:
        yield
        index_db.mark_built(store_path)
    finally:
        _stop_building(store_path)


def _start_building(store_path: Path) -> None:
    """Record the build; nested opens of this store reuse its location (`open_store`)."""
    _BUILDING.add(str(Path(store_path).resolve()))
    register_building_location(StoreLocation.at(Path(store_path).resolve()))


def _stop_building(store_path: Path) -> None:
    _BUILDING.discard(str(Path(store_path).resolve()))
    unregister_building_location(store_path)


def build_index(store_path: Path, root: Path) -> None:
    """Drop whatever the index holds for this store and build it again from the sources."""
    from sldb.api.stores.store_declaration import declaration_path
    from sldb.api.stores.store_skeleton import write_empty_store
    from sldb.api.stores.update_store_indexes import update_store_indexes

    legacy = _legacy_index(store_path)
    with building(store_path):
        write_empty_store(store_path, built=False)
        if declaration_path(store_path).is_file() or legacy is not None:
            (from_declaration if declaration_path(store_path).is_file() else from_legacy_roster)(store_path, root, legacy)
        update_store_indexes(store_path, str(root), wait=True)


def _build_missing(store_path: Path) -> bool:
    """`ensure_index` for a store read before it was ever opened (a linked store)."""
    from sldb.store.layout import project_root

    if not Path(store_path).is_dir() or index_db.is_built(store_path):
        return False
    return ensure_index(store_path, project_root(store_path))


def _register() -> None:
    from sldb.store import io as store_io

    if _build_missing not in store_io.BUILD_MISSING_INDEX:
        store_io.BUILD_MISSING_INDEX.append(_build_missing)


_register()


def _legacy_index(store_path: Path):
    from sldb.store.io.store_index import StoreIndexIO

    if not (store_index_path(store_path).is_file() or legacy_store_index_path(store_path).is_file()):
        return None
    try:
        return StoreIndexIO.load(store_path)
    except Exception:
        return None
