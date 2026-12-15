"""A shard directory as it was listed: the index rows under one (kind, model), one query each."""

from __future__ import annotations

from pathlib import Path
from typing import TypeVar

from sldb.store.io import index_db
from sldb.store.io.shard_cache import cached, delete_shard

T = TypeVar("T")


def _dir_key(shards_dir: Path) -> index_db.Key | None:
    """A shard directory names (kind, model): the key of a record inside it, without the name."""
    key = index_db.key_of(Path(shards_dir) / "_.yaml")
    return None if key is None else index_db.Key(key.db_path, key.scope, key.kind, key.model)


def list_shard_names(shards_dir: Path) -> list[str]:
    key = _dir_key(shards_dir)
    return [] if key is None or not key.db_path.is_file() else index_db.names(key)


def load_shards(shards_dir: Path, shard_type: type[T], copy: bool = True) -> list[T]:
    """Every record in a shard directory, by name, in one query."""
    return [shard for _, shard in load_named_shards(shards_dir, shard_type, copy)]


def load_named_shards(shards_dir: Path, shard_type: type[T], copy: bool = True) -> list[tuple[str, T]]:
    """(name, record) of every record in a shard directory, by name, in one query."""
    key = _dir_key(shards_dir)
    if key is None or not key.db_path.is_file():
        return []
    found = [(name, cached(str(Path(shards_dir) / f"{name}.yaml"), rev, data, shard_type)) for name, rev, data in index_db.records_of(key)]
    return [(name, shard.model_copy(deep=True) if copy else shard) for name, shard in found]


def has_shards(shards_dir: Path) -> bool:
    return bool(list_shard_names(shards_dir))


def prune_shards(shards_dir: Path, current_names: set) -> None:
    """Delete every shard whose document is no longer tracked (PLAN 15 capa 5: a document
    untracked or deleted loses its semantic/sections shard right away, not just its entry
    in an aggregate that happens to get rebuilt without it)."""
    for name in list_shard_names(shards_dir):
        if name not in current_names:
            delete_shard(Path(shards_dir) / f"{name}.yaml")
