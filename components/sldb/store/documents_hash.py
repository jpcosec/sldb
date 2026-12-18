"""A model's roster_hash without re-reading every shard on every write: the cache is keyed
by the model's own roster hash (read cheaply from its small models_index), so a fresh
operation that finds nothing moved reuses it verbatim. Reconciliation lives in
`documents_hash_get`, disk reads in `documents_hash_disk`, state in `documents_hash_state`;
dirty tracking per namespace lives in `documents_dirty`, forwarded below."""
from __future__ import annotations

from pathlib import Path

from sldb.store import documents_dirty
from sldb.store.documents_hash_disk import compose_entries, hash_entries, on_disk_hash
from sldb.store.documents_hash_get import get_entries, restamp
from sldb.store.documents_hash_state import ENTRIES, GEN
from sldb.store.models import DocumentEntry
from sldb.ports.process_caches import register_process_cache


def new_operation(s_path: Path | None = None) -> None:
    """Bumps this store's operation generation (or, with no store, drops everything): a cache
    entry from a prior generation is re-validated against the on-disk roster hash before its
    next use — reused untouched if nothing moved it, recomposed otherwise."""
    if s_path is None:
        ENTRIES.clear()
        GEN.clear()
        documents_dirty.clear_all()
        return
    GEN[str(s_path)] = GEN.get(str(s_path), 0) + 1


def _forget_operation(store: str) -> int:
    """`new_operation` for one store, as `forget_process_caches(store)` counts it (one invalidation)."""
    new_operation(Path(store))
    return 1


register_process_cache("store.documents_hash.new_operation", lambda: new_operation(None), forget_store=_forget_operation)


def invalidate(s_path: Path, model_name: str) -> None:
    """Drop one model's cache and every namespace's dirty baseline: something moved a document's
    hashes outside `note`/`forget`, so both rebuild (full comparison, not a dirty set) next."""
    ENTRIES.pop((str(s_path), model_name), None)
    documents_dirty.invalidate(s_path, model_name)


def _on_disk_hash_b(s_path: Path, model_name: str) -> str | None:
    return on_disk_hash(s_path, model_name)


def _compose(s_path: Path, model_name: str) -> dict[str, DocumentEntry]:
    return compose_entries(s_path, model_name)


def _hash_b(entries: dict[str, DocumentEntry]) -> str:
    return hash_entries(entries)


def _get(s_path: Path, model_name: str, need_hash: bool = True) -> tuple[str, dict[str, DocumentEntry]]:
    # `need_hash=False` (from `note`/`forget`): reconciling still happens, but the roster
    # hash is not recomputed over every entry — that made each noted write linear in the
    # roster, the batch quadratic. The next caller needing it computes it once.
    return get_entries(s_path, model_name, need_hash, _compose)


def note(s_path: Path, model_name: str, entry: DocumentEntry) -> None:
    """This document's shard was just written as `entry`."""
    _, entries = _get(s_path, model_name, need_hash=False)
    entries[entry.name] = entry
    restamp(s_path, model_name, entries)
    documents_dirty.mark(s_path, model_name, entry.name)


def forget(s_path: Path, model_name: str, doc_name: str) -> None:
    """This document's shard was just deleted."""
    _, entries = _get(s_path, model_name, need_hash=False)
    entries.pop(doc_name, None)
    restamp(s_path, model_name, entries)
    documents_dirty.mark(s_path, model_name, doc_name)


def roster_hash_of(s_path: Path, model_name: str) -> str:
    """This model's roster hash: the signature of its document list."""
    return _get(s_path, model_name)[0]


hash_b_of = roster_hash_of   # deprecated alias


def count_of(s_path: Path, model_name: str) -> int:
    return len(_get(s_path, model_name)[1])


def entries_of(s_path: Path, model_name: str) -> list[DocumentEntry]:
    return [e.model_copy() for e in _get(s_path, model_name)[1].values()]


def entries_kept(s_path: Path, model_name: str, keep) -> list[DocumentEntry]:
    """`entries_of` for the entries `keep(name, path)` accepts, copying only those."""
    return [e.model_copy() for e in _get(s_path, model_name)[1].values() if keep(e.name, e.path)]


def dirty_names(s_path: Path, model_name: str, namespace: str) -> set[str] | None:
    """Names noted/forgotten in `namespace` ("semantic", "sections", ...) since its last
    `clear_dirty` — or None with no baseline to trust: the caller's cue to compare every
    document once instead."""
    return documents_dirty.names(s_path, model_name, namespace)


def clear_dirty(s_path: Path, model_name: str, namespace: str) -> None:
    """This namespace's consumer just brought every one of this model's documents current."""
    documents_dirty.clear(s_path, model_name, namespace)
