"""Every record a registered model owns in its store's index: its node, its documents and its
derived records."""

from __future__ import annotations

from pathlib import Path

from sldb.store import documents_hash
from sldb.store.io import invalidate_index_cache
from sldb.store.io.shards import delete_shard, invalidate_shard_cache, list_shard_names
from sldb.store.layout import documents_shards_dir, edges_model_shard_path, edges_shards_dir, sections_shards_dir, semantic_shards_dir

_SHARD_DIRS = (documents_shards_dir, sections_shards_dir, semantic_shards_dir, edges_shards_dir)


def drop_model_files(sp: Path, root: Path, name: str, models_index: str, documents_index: str) -> None:
    """Delete the model's node and every record under it; the caller holds the store lock."""
    for path in (root / models_index, edges_model_shard_path(sp, name)):
        delete_shard(path)
    for shard_dir in _SHARD_DIRS:
        for doc in list_shard_names(shard_dir(sp, name)):
            delete_shard(shard_dir(sp, name) / f"{doc}.yaml")
    forget_store_caches(sp, name)


def forget_store_caches(sp: Path, name: str) -> None:
    """Drop every in-memory copy of the store's indexes and of one model's shards."""
    invalidate_shard_cache()
    invalidate_index_cache()
    documents_hash.invalidate(sp, name)
