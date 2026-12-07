"""Per-document records for the documents, semantic, sections and edges indexes (PLAN 15 capas 5
and 7), one row each in the store's SQLite index (`sldb.store.io.index_db`) — they used to be one
YAML file per document under `.sldb/core/documents/` and `.sldb_cache/{semantic,sections,edges}/`,
and callers still name each one by that path. Loads are cached by (path, rev): the rev a row got
from the write that made it, so another process's write is seen on the next load."""

from __future__ import annotations

from pathlib import Path
from typing import TypeVar

from sldb.store.io import index_db
from sldb.store.io.shard_cache import cached_instance, cached_shard, delete_shard, invalidate_shard_cache, save_shard
from sldb.store.io.shard_dirs import has_shards, list_shard_names, load_named_shards, load_shards, prune_shards
from sldb.store.models import DocSections, DocumentEntry, EdgeContribution, SemanticDocumentRecord

__all__ = ["delete_shard", "has_shards", "invalidate_shard_cache", "list_shard_names", "load_named_shards", "load_shards", "prune_shards"]

E = TypeVar("E", bound=EdgeContribution)


def load_semantic_shard(path: Path) -> SemanticDocumentRecord | None:
    return cached_shard(path, SemanticDocumentRecord)


def save_semantic_shard(path: Path, record: SemanticDocumentRecord) -> None:
    save_shard(path, record)


def load_sections_shard(path: Path) -> DocSections | None:
    return cached_shard(path, DocSections)


def save_sections_shard(path: Path, doc_sections: DocSections) -> None:
    save_shard(path, doc_sections)


def load_edges_shard(path: Path, shard_type: type[E], copy: bool = True) -> E | None:
    """An edges shard (DocEdges, ModelEdges or the store's EdgeContribution); `copy=False`: the cached one, read-only."""
    return (cached_shard if copy else cached_instance)(path, shard_type)


def save_edges_shard(path: Path, shard: EdgeContribution) -> None:
    save_shard(path, shard)


def load_document_shard(path: Path) -> DocumentEntry | None:
    return cached_shard(path, DocumentEntry)


def save_document_shard(path: Path, entry: DocumentEntry, file_state: tuple[int, int] | None = None) -> None:
    """`file_state` (mtime_ns, size): the file the entry was hashed from, for stale detection."""
    save_shard(path, entry, file_state)


def shard_exists(path: Path) -> bool:
    return shard_rev(path) is not None


def shard_rev(path: Path) -> int | None:
    """The generation that last wrote this record; None when there is none."""
    key = index_db.key_of(path)
    return None if key is None else index_db.rev_of(key)
