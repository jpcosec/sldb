"""One document's sections shard (PLAN 15 capa 5): the shard, keyed by `source_hash`, is the
cache — a document whose `source_hash` matches what its shard already says is left unparsed; a
new or changed one is parsed and its shard (re)written, on its own, no other document's
shard is read or rewritten."""

from __future__ import annotations

from sldb.store.io.shards import load_sections_shard, save_sections_shard
from sldb.store.layout import sections_shard_path
from sldb.store.models import DocSections
from sldb.store.section_paths import SECTION_INDEX_VERSION


def sync_doc_shard(store_path, doc, d_path, m_entry, report, process_doc_sections) -> DocSections:
    """This document's sections shard, current: reused untouched when its `source_hash` already
    matches what the shard on disk carries, (re)parsed and (re)written otherwise.
    `process_doc_sections` is section_rebuild's own parser, passed in rather than imported
    back (this module is the one section_rebuild imports)."""
    path = sections_shard_path(store_path, m_entry.name, doc.name)
    cached = load_sections_shard(path)
    if cached is not None and cached.source_hash == doc.source_hash and cached.sections_version == SECTION_INDEX_VERSION:
        return _reused(cached, report)
    fresh = process_doc_sections(doc, d_path, report).model_copy(update={"source_hash": doc.source_hash, "sections_version": SECTION_INDEX_VERSION})
    save_sections_shard(path, fresh)
    if store_path:
        _record_merkle(store_path, m_entry.name, doc.name, d_path, fresh)
    return fresh


def _record_merkle(store_path, model: str, name: str, d_path, fresh: DocSections) -> None:
    """The document's section hashes, from the same text its sections were parsed from."""
    from sldb.store.section_merkle import record_sections
    from sldb.store.source_read import read_source_text

    try:
        record_sections(store_path, model, name, read_source_text(d_path), fresh.sections)
    except (OSError, UnicodeDecodeError):
        return


def _reused(cached: DocSections, report) -> DocSections:
    report.docs_processed += 1
    if not cached.sections:
        report.docs_empty_sections += 1
    return cached
