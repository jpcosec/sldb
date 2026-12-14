"""A model's roster_hash, kept without re-reading every document shard on every write (PLAN 15
capa 7), extended in capa 8 to also serve the composed entries themselves and to persist
across operations: the cache is keyed by the model's own roster_hash (read cheaply from its small
models_index file, not from the shards), so a fresh operation that finds nothing moved reuses
it verbatim — never recomposing all shards just because a new Store/World/CLI command
started. `note`/`forget` update it in place as this operation's own writes touch shards; a
mismatch against the on-disk roster_hash (a hand edit, or `stores update`'s own full rescan)
recomposes once. `entries_of` hands out copies — a caller mutating one of its own is not
mutating this cache's.

Dirty tracking per namespace (one consumer's catch-up must not erase what another still
needs) lives in `documents_dirty`, called from here so `note`/`forget` stay each caller's
only touch point: `dirty_names`/`clear_dirty` below just forward to it."""

from __future__ import annotations

from pathlib import Path

from sldb.store import documents_dirty
from sldb.store.hashing import hash_document_entries
from sldb.store.models import DocumentEntry

# (roster hash or None when `note`/`forget` moved the entries since it was computed, entries,
# generation, the on-disk roster hash the entries were last reconciled with). The baseline is
# what lets `_get` tell "the disk index has not moved" (any divergence of the cached hash from
# it is this process's own noted writes, whose summary may legitimately lag behind on disk
# while a batch defers it) from "someone else moved a shard": without it every noted write
# after a generation bump recomposed all shards, which made a batch of tracks quadratic.
_ENTRIES: dict[tuple[str, str], tuple[str | None, dict[str, DocumentEntry], int, str | None]] = {}
_GEN: dict[str, int] = {}


def new_operation(s_path: Path | None = None) -> None:
    """Bumps this store's operation generation (or, with no store, drops everything): a cache
    entry from a prior generation is re-validated against the on-disk roster hash before its
    next use — reused untouched if nothing moved it, recomposed otherwise."""
    if s_path is None:
        _ENTRIES.clear()
        _GEN.clear()
        documents_dirty.clear_all()
        return
    _GEN[str(s_path)] = _GEN.get(str(s_path), 0) + 1


def invalidate(s_path: Path, model_name: str) -> None:
    """Drop one model's cache and every namespace's dirty baseline: something moved a document's
    hashes outside `note`/`forget`, so both rebuild (full comparison, not a dirty set) next."""
    _ENTRIES.pop((str(s_path), model_name), None)
    documents_dirty.invalidate(s_path, model_name)


def _on_disk_hash_b(s_path: Path, model_name: str) -> str | None:
    """The roster hash the index records — its own child, not the model node (which also folds
    in the contract): this cache keys on the document list only."""
    from sldb.store.io import load_models_index, load_store_index
    from sldb.store.layout import project_root

    entry = next((m for m in load_store_index(s_path).models if m.name == model_name), None)
    return None if entry is None else load_models_index(project_root(s_path) / entry.models_index).roster_hash


def _compose(s_path: Path, model_name: str) -> dict[str, DocumentEntry]:
    from sldb.store.io.shard_compose import compose_documents_entries

    return {e.name: e for e in compose_documents_entries(s_path, model_name)}


def _hash_b(entries: dict[str, DocumentEntry]) -> str:
    return hash_document_entries((e.name, e.hash_c, e.hash_d) for e in entries.values())


def _get(s_path: Path, model_name: str, need_hash: bool = True) -> tuple[str, dict[str, DocumentEntry]]:
    # `need_hash=False` (from `note`/`forget`, which mutate the entries and discard the hash):
    # reconciling with the disk still happens, but the roster hash is not recomputed over every
    # entry — that made each noted write linear in the roster, the batch quadratic. The next
    # caller that needs the hash computes it once, however many notes came before.
    key, gen = (str(s_path), model_name), _GEN.get(str(s_path), 0)
    cached = _ENTRIES.get(key)
    disk: str | None = None
    if cached is not None:
        known, entries, cached_gen, baseline = cached
        if cached_gen == gen:
            return _resolved(key, entries, gen, baseline, known, need_hash, invalidate_baseline=True), entries
        disk = _on_disk_hash_b(s_path, model_name)
        if baseline is not None and disk == baseline:
            return _resolved(key, entries, gen, disk, known, need_hash), entries
        if known is not None and disk == known:
            return _resolved(key, entries, gen, disk, known, need_hash), entries
    entries = _compose(s_path, model_name)
    if disk is None:
        disk = _on_disk_hash_b(s_path, model_name)
    _ENTRIES[key] = (_hash_b(entries), entries, gen, disk)
    return _ENTRIES[key][0], entries  # type: ignore[return-value]


def _resolved(key, entries, gen, baseline, known, need_hash, invalidate_baseline: bool = False) -> str:
    """Re-stamp the entry at `gen`/`baseline`; the roster hash only when it is not already known
    and the caller asked for it (it may stay None for `note`/`forget` to fill in later).

    Computing a fresh hash in the generation that the notes moved is not a reconciliation with
    the disk: the baseline (the disk hash at the last compose) no longer describes these
    entries, so it is dropped — the next generation revalidates against the disk hash (the
    summary stamp, or a recompose). Keeping it would trust this cache over a disk that was
    wiped and recreated to exactly the baseline state (an empty roster) in between."""
    if known is None and need_hash:
        known = _hash_b(entries)
        if invalidate_baseline:
            baseline = None
    _ENTRIES[key] = (known, entries, gen, baseline)
    return known  # type: ignore[return-value]


def _restamp(s_path: Path, model_name: str, entries: dict[str, DocumentEntry]) -> None:
    # No rehash here: hashing every entry per noted write is itself quadratic in a batch; the
    # hash is recomputed lazily by the next `_get` that needs it. The on-disk baseline stands.
    key = (str(s_path), model_name)
    previous = _ENTRIES.get(key)
    _ENTRIES[key] = (None, entries, _GEN.get(str(s_path), 0), previous[3] if previous else None)


def note(s_path: Path, model_name: str, entry: DocumentEntry) -> None:
    """This document's shard was just written as `entry`."""
    _, entries = _get(s_path, model_name, need_hash=False)
    entries[entry.name] = entry
    _restamp(s_path, model_name, entries)
    documents_dirty.mark(s_path, model_name, entry.name)


def forget(s_path: Path, model_name: str, doc_name: str) -> None:
    """This document's shard was just deleted."""
    _, entries = _get(s_path, model_name, need_hash=False)
    entries.pop(doc_name, None)
    _restamp(s_path, model_name, entries)
    documents_dirty.mark(s_path, model_name, doc_name)


def roster_hash_of(s_path: Path, model_name: str) -> str:
    """This model's roster hash: the signature of its document list."""
    return _get(s_path, model_name)[0]


hash_b_of = roster_hash_of   # deprecated alias


def count_of(s_path: Path, model_name: str) -> int:
    return len(_get(s_path, model_name)[1])


def entries_of(s_path: Path, model_name: str) -> list[DocumentEntry]:
    return [e.model_copy() for e in _get(s_path, model_name)[1].values()]


def dirty_names(s_path: Path, model_name: str, namespace: str) -> set[str] | None:
    """Names noted/forgotten in `namespace` ("semantic", "sections", ...) since its last
    `clear_dirty` — or None with no baseline to trust: the caller's cue to compare every
    document once instead."""
    return documents_dirty.names(s_path, model_name, namespace)


def clear_dirty(s_path: Path, model_name: str, namespace: str) -> None:
    """This namespace's consumer just brought every one of this model's documents current."""
    documents_dirty.clear(s_path, model_name, namespace)
