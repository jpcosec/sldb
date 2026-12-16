"""The cache of index records loaded in this process, by (path, rev), and the writes and
deletes that keep it true (`sldb.store.io.shards`)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, TypeVar

from sldb.store.io import index_db
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

T = TypeVar("T")

_SHARDS = register_process_cache("store.io.shard_cache._SHARDS", BoundedCache(max_entries=4096))
#: Called whenever the cache is dropped (a rollback, a model's files removed): a reader that
#: keeps parsed records by rev elsewhere (`sldb.store.edge_index.store_layer`) drops them too,
#: since a rolled-back generation hands out the same revs again.
_ON_INVALIDATE: list[Callable[[], None]] = []


def _key(path: Path) -> index_db.Key:
    key = index_db.key_of(path)
    if key is None:
        raise ValueError(f"{path} names no index record")
    return key


def cached(cache_key: str, rev: int, data: dict[str, Any], shard_type: type[T]) -> T:
    """The instance of a row at `rev`, built once per revision."""
    hit = _SHARDS.get(cache_key)
    if hit is None or hit[0] != rev:
        hit = _SHARDS[cache_key] = (rev, shard_type(**data))
    return hit[1]


def cached_instance(path: Path, shard_type: type[T]) -> T | None:
    record = index_db.key_of(path)
    found = None if record is None else index_db.read(record)  # a name no record can have: none
    if found is None:
        _SHARDS.pop(str(path), None)
        return None
    return cached(str(path), found[0], found[1], shard_type)


# Loads hand out a copy, never the cached instance: a caller that edits what it loaded and saves
# it back would otherwise be compared against its own edit, and `save_shard` would skip the write.
def cached_shard(path: Path, shard_type: type[T]) -> T | None:
    found = cached_instance(path, shard_type)
    return None if found is None else found.model_copy(deep=True)


def invalidate_shard_cache() -> None:
    _SHARDS.clear()
    for forget in _ON_INVALIDATE:
        forget()


def _forget_shards(store: str) -> int:
    """`invalidate_shard_cache` as `forget_process_caches(store)` counts it (one whole-cache invalidation)."""
    invalidate_shard_cache()
    return 1


register_process_cache("store.io.shard_cache.invalidate_shard_cache", invalidate_shard_cache, forget_store=_forget_shards)


def on_invalidate(forget: Callable[[], None]) -> None:
    """Call `forget` whenever this cache is dropped."""
    if forget not in _ON_INVALIDATE:
        _ON_INVALIDATE.append(forget)


def save_shard(path: Path, value: Any, file_state: tuple[int, int] | None = None) -> None:
    """Write only when the content differs from the record already there."""
    if file_state is None and cached_instance(path, type(value)) == value:
        return
    rev = index_db.write(_key(path), value.model_dump(), file_state)
    _SHARDS[str(path)] = (rev, value.model_copy(deep=True))


def delete_shard(path: Path) -> None:
    """Drop the shard's row and, in a pre-SQLite store where the shard is still the YAML
    file at `path`, the file too: `stores rebuild-index` reads a legacy roster from those
    files, so one left behind resurrects the document it named."""
    key = index_db.key_of(path)
    if key is not None:
        index_db.delete(key)
    _SHARDS.pop(str(path), None)
    path.unlink(missing_ok=True)
