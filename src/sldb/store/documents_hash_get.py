"""Reconciling `documents_hash`'s cache with the disk: reuse it untouched when nothing
moved, recompose once when someone else did, and stamp a fresh hash only when asked."""
from __future__ import annotations

from pathlib import Path

from sldb.store.documents_hash_disk import hash_entries, on_disk_hash
from sldb.store.documents_hash_state import ENTRIES, GEN
from sldb.store.models import DocumentEntry


def get_entries(s_path, model_name, need_hash, compose):
    """`(roster_hash, entries)` for a model, reconciled with the disk. `compose` is the
    caller's shard composer, resolved by `documents_hash` so its `_compose` stays patchable."""
    key, gen = (str(s_path), model_name), GEN.get(str(s_path), 0)
    cached = ENTRIES.get(key)
    if cached is None:
        return _compose_and_cache(key, gen, None, s_path, model_name, compose)
    return _get_cached(key, cached, gen, need_hash, s_path, model_name, compose)


def _get_cached(key, cached, gen, need_hash, s_path, model_name, compose):
    known, entries, cached_gen, baseline = cached
    if cached_gen == gen:
        return resolved(key, entries, gen, baseline, known, need_hash, invalidate_baseline=True), entries
    disk = on_disk_hash(s_path, model_name)
    if _matches(disk, baseline, known):
        return resolved(key, entries, gen, disk, known, need_hash), entries
    return _compose_and_cache(key, gen, disk, s_path, model_name, compose)


def _matches(disk, baseline, known) -> bool:
    return (baseline is not None and disk == baseline) or (known is not None and disk == known)


def _compose_and_cache(key, gen, disk, s_path, model_name, compose):
    entries = compose(s_path, model_name)
    if disk is None:
        disk = on_disk_hash(s_path, model_name)
    hashed = hash_entries(entries)
    ENTRIES[key] = (hashed, entries, gen, disk)
    return hashed, entries


def resolved(key, entries, gen, baseline, known, need_hash, invalidate_baseline: bool = False) -> str:
    """Re-stamp the entry at `gen`/`baseline`; the roster hash only when not already known
    and the caller asked for it (it may stay None for `note`/`forget` to fill in later).

    Computing a fresh hash in the generation that the notes moved is not a reconciliation
    with the disk: the baseline (the disk hash at the last compose) no longer describes
    these entries, so it is dropped — the next generation revalidates against the disk
    hash (the summary stamp, or a recompose). Keeping it would trust this cache over a
    disk that was wiped and recreated to exactly the baseline state (an empty roster)."""
    known, baseline = _maybe_hash(entries, baseline, known, need_hash, invalidate_baseline)
    ENTRIES[key] = (known, entries, gen, baseline)
    return known  # type: ignore[return-value]


def _maybe_hash(entries, baseline, known, need_hash, invalidate_baseline):
    if known is None and need_hash:
        known = hash_entries(entries)
        if invalidate_baseline:
            baseline = None
    return known, baseline


def restamp(s_path: Path, model_name: str, entries: dict[str, DocumentEntry]) -> None:
    # No rehash here: hashing every entry per noted write is itself quadratic in a batch; the
    # hash is recomputed lazily by the next caller that needs it. The on-disk baseline stands.
    key = (str(s_path), model_name)
    previous = ENTRIES.get(key)
    ENTRIES[key] = (None, entries, GEN.get(str(s_path), 0), previous[3] if previous else None)
