"""What a rolled-back transaction forgets and removes (`TransactionState.rollback`): every in-memory
copy of the models it touched and of the indexes, and the files it created."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

from sldb.stores.schema.model_registry.model_files import forget_store_caches
from sldb.store.edge_index.compose import invalidate_composed_edge_indexes
from sldb.store.io import invalidate_index_cache
from sldb.store.io.shards import invalidate_shard_cache


def forget_all_caches(store_path: Path, models: Iterable[str]) -> None:
    """The existing invalidation functions, so no in-memory copy outlives the restore."""
    for model in sorted(models):
        forget_store_caches(store_path, model)
    invalidate_index_cache()
    invalidate_shard_cache()
    invalidate_composed_edge_indexes()


def unlink_quietly(path: Path) -> bool:
    """Remove a file the transaction created; False when it cannot be removed."""
    try:
        path.unlink(missing_ok=True)
        return True
    except OSError:
        return False
