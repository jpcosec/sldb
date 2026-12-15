"""The state of a store's edges records, cheaply: every write to the SQLite index moves its
generation (`sldb.store.io.index_db.generation`), so one query says whether a composed index is
still what the records say."""

from __future__ import annotations

from pathlib import Path
from sldb.ports.process_caches import register_process_cache

_REBUILDS = register_process_cache("store.edge_index.shard_signature._REBUILDS", {})


def note_rebuild(store_path: Path) -> None:
    """This process just rewrote records of that store."""
    _REBUILDS[str(store_path.resolve())] = _REBUILDS.get(str(store_path.resolve()), 0) + 1


def shards_signature(store_path: Path) -> tuple:
    """(rebuilds seen here, the index generation)."""
    from sldb.store.io import index_db

    return (_REBUILDS.get(str(store_path.resolve()), 0), index_db.generation(store_path))
