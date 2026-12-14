"""Shared cache state for `documents_hash`: entries and operation generations.

Kept apart from `documents_hash` (public API) and `documents_hash_get`
(reconciliation) so both can share one state without importing each other.
"""
from __future__ import annotations

from sldb.store.models import DocumentEntry

# (roster hash or None when `note`/`forget` moved the entries since it was computed, entries,
# generation, the on-disk roster hash the entries were last reconciled with). The baseline is
# what lets the reconciliation tell "the disk index has not moved" (any divergence of the
# cached hash from it is this process's own noted writes, whose summary may legitimately lag
# behind on disk while a batch defers it) from "someone else moved a shard": without it every
# noted write after a generation bump recomposed all shards, which made a batch quadratic.
ENTRIES: dict[tuple[str, str], tuple[str | None, dict[str, DocumentEntry], int, str | None]] = {}
GEN: dict[str, int] = {}
