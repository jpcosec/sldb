"""Bringing one model's sections shards current (PLAN 15 capa 5): skipped whole when the
model's model_hash has not moved; otherwise every document's shard synced (`section_doc_
contribution.sync_doc_shard`) and shards of documents no longer tracked pruned. The
markdown parsing itself stays in section_rebuild.py; this is the per-model plumbing around
it, split out to keep both files under this project's own line-count rule."""

from __future__ import annotations

import logging
import os
from pathlib import Path

from sldb.store import documents_hash
from sldb.store.io import load_models_index, save_models_index
from sldb.store.io.shards import has_shards, prune_shards
from sldb.store.layout import sections_index_relpath, sections_shards_dir
from sldb.store.section_doc_contribution import sync_doc_shard
from sldb.store.section_paths import section_cache_key
from sldb.store.source_read import unreadable_reason

logger = logging.getLogger(__name__)


def process_model_sections(m_entry, root, report, store_path: Path | None, process_doc_sections) -> None:
    m_idx = load_models_index(root / m_entry.models_index)
    key = section_cache_key(m_idx)
    if _built_and_kept(store_path, m_entry, m_idx, key):
        return
    start = len(report.missing_paths)
    current = _sync_model_sections(store_path, m_entry, m_idx, root, report, process_doc_sections)
    _warn_missing(report, start, m_entry.name)
    _mark_has_sections(store_path, m_entry, m_idx, root, current)
    _remember_built(store_path, m_entry.name, key)


def _built_and_kept(store_path: Path | None, m_entry, m_idx, key) -> bool:
    from sldb.store import built_cache

    return bool(store_path) and built_cache.get(store_path, "sections_shards", m_entry.name, key) is not None and _shards_kept(sections_shards_dir(store_path, m_entry.name), m_idx)


def _remember_built(store_path: Path | None, model_name: str, key) -> None:
    from sldb.store import built_cache

    if store_path:
        built_cache.put(store_path, "sections_shards", model_name, key, True)


def _warn_missing(report, start: int, model_name: str) -> None:
    """One summary line for the documents this model found missing since `start`."""
    if missing := report.missing_paths[start:]:
        logger.warning(missing_summary({model_name: len(missing)}, missing))


def _mark_has_sections(store_path: Path, m_entry, m_idx, root, current: set[str]) -> None:
    if current and not m_idx.sections_index:
        m_idx.sections_index = sections_index_relpath(store_path, m_entry.name)
        save_models_index(root / m_entry.models_index, m_idx)


def _sync_model_sections(store_path, m_entry, m_idx, root, report, process_doc_sections) -> set[str]:
    """PLAN 15 capa 8: `entries` is this operation's own cache (composed from shards at most
    once); every document's file is still cheaply checked to exist (as before, for pruning
    correctness), but only one in the dirty set (or every one, with no trustworthy baseline)
    is actually opened and re-synced — an untouched document's sections shard is never read
    just to confirm it agrees with a source_hash that has not moved."""
    entries = {e.name: e for e in documents_hash.entries_of(store_path, m_entry.name)}
    dirty = documents_hash.dirty_names(store_path, m_entry.name, "sections") if has_shards(sections_shards_dir(store_path, m_entry.name)) else None  # no shards: no baseline
    current = {doc.name for doc in entries.values() if _sync_one_section(store_path, doc, m_entry, root, report, process_doc_sections, dirty is None or doc.name in dirty)}
    if store_path:
        prune_shards(sections_shards_dir(store_path, m_entry.name), current)
    documents_hash.clear_dirty(store_path, m_entry.name, "sections")
    return current


def _sync_one_section(store_path, doc, m_entry, root, report, process_doc_sections, do_sync: bool) -> bool:
    d_path = root / doc.path
    if unreadable_reason(root, d_path) is not None:
        return False  # not read (source_read): `stores check` and `stores update` name it
    if not d_path.exists():
        _missing_doc(doc, d_path, root, report)
        return False
    if do_sync:
        sync_doc_shard(store_path, doc, d_path, m_entry, report, process_doc_sections)
    return True


def _missing_doc(doc, d_path, root, report) -> None:
    """Counted and listed, not logged: a store whose generated documents (say
    `knowledge/symbols/`, ignored by git) are absent printed one line per document on every
    write; `process_model_sections` logs one summary line instead."""
    report.docs_skipped_missing += 1
    report.verbose.append(f"sections: {doc.name} — missing file {d_path}")
    report.missing_paths.append(Path(os.path.relpath(d_path, root)).as_posix())


def missing_summary(per_model: dict[str, int], paths: list[str]) -> str:
    models = ", ".join(f"{name}: {n}" for name, n in sorted(per_model.items()))
    return f"Sections rebuild: {len(paths)} documents missing on disk ({models}); e.g. {', '.join(sorted(paths)[:3])}; `sldb stores prune-missing --apply` drops them from the store"


def _shards_kept(shards_dir: Path, m_idx) -> bool:
    """The user cache says the shards are current; they are only if they are still there. A
    deleted `.sldb_cache/` (then `.sldb/runtime/`) left the cache trusting shards that no longer existed, so no
    rebuild (nor `stores update`) brought sections back."""
    from sldb.store.io.shards import has_shards

    return not m_idx.documents_count or has_shards(shards_dir)

