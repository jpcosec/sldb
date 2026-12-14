"""One contribution of a `store_layer`: a record's nodes as read and as stamped, kept by rev."""

from __future__ import annotations

from dataclasses import dataclass

from sldb.store.models import EdgeContribution, EdgeNodeRecord, EdgeRecord


@dataclass(frozen=True)
class Part:
    """One contribution. `raw` are its nodes as read (one object per record rev, so the same
    object while the record does not move); `nodes` the same stamped; `special` the stamped
    nodes a `ResolveContext` reads."""

    key: tuple[str, str, str]
    rev: int
    shard: EdgeContribution
    raw: list[EdgeNodeRecord]
    nodes: list[EdgeNodeRecord]
    edges: list[EdgeRecord]
    special: list[EdgeNodeRecord]
    documents: list[EdgeNodeRecord]
