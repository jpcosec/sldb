from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from sldb.store import documents_hash
from sldb.store.io import (
    load_models_index,
    load_semantic_dag,
    load_store_index,
    save_semantic_dag,
)
from sldb.store.io.shards import has_shards, prune_shards, save_document_shard
from sldb.store.layout import documents_shard_path, semantic_shards_dir
from sldb.store.semantic_dag_sync import sync_semantic_dag
from sldb.store.semantic_doc_contribution import current_semantics, semantics_drifted, sync_doc_shard
from sldb.store.source_read import unreadable_reason


def _slugify(text: str) -> str:
    return re.sub(r"[^\w]+", "-", text.lower()).strip("-")


@dataclass
class RebuildReport:
    docs_processed: int = 0
    docs_skipped_missing: int = 0
    docs_empty_sections: int = 0
    headings_no_map: int = 0
    models_unresolved: list[str] = field(default_factory=list)  # skipped: their class does not import
    verbose: list[str] = field(default_factory=list)
    missing_paths: list[str] = field(default_factory=list)  # project-relative; logged once per sections pass


def _sync_model(store_path, m_entry, root, resolver, py_path, report, new_tags: set) -> None:
    """Every document's semantic shard brought current; skipped whole when the model's
    roster_hash (covering every one of its documents) has not moved since the last sync — no
    shard is even opened (PLAN 15 capa 5)."""
    from sldb.store import built_cache

    m_idx = load_models_index(root / m_entry.models_index)
    key = built_cache.model_key(m_idx)
    if built_cache.get(store_path, "semantic_shards", m_entry.name, key) is not None and (not m_idx.documents_count or has_shards(semantic_shards_dir(store_path, m_entry.name))) and not semantics_drifted(m_idx, m_entry, resolver, py_path):
        return  # cached, and the shards it vouches for are still on disk
    _sync_model_docs(store_path, m_entry, m_idx, root, resolver, py_path, report, new_tags)
    built_cache.put(store_path, "semantic_shards", m_entry.name, key, True)


def _sync_model_docs(store_path, m_entry, m_idx, root, resolver, py_path, report, new_tags: set) -> None:
    """PLAN 15 capa 7: a document's own shard (path, source_hash, content_hash, semantic_tags) is
    rewritten only when its semantic_tags actually changed by this sync — not the whole
    model's documents index, and not every document's shard just because one changed. PLAN
    15 capa 8: with a trustworthy dirty set (this operation's own writes, or a prior sync's
    clean baseline), only those documents are even opened — an untouched one's semantic
    shard is never read just to confirm it agrees with a source_hash that has not moved."""
    entries = {e.name: e for e in documents_hash.entries_of(store_path, m_entry.name)}
    dirty = documents_hash.dirty_names(store_path, m_entry.name, "semantic") if has_shards(semantic_shards_dir(store_path, m_entry.name)) else None  # no shards: no baseline
    to_sync = _to_sync(entries, dirty, current_semantics(m_entry, resolver, py_path), m_idx, m_entry, resolver, py_path)
    for doc in to_sync:
        _sync_one(store_path, doc, m_entry, root, resolver, py_path, report, new_tags)
    prune_shards(semantic_shards_dir(store_path, m_entry.name), set(entries))
    documents_hash.clear_dirty(store_path, m_entry.name, "semantic")


def _to_sync(entries, dirty, current, m_idx, m_entry, resolver, py_path):
    """Documents to open: all without a trustworthy baseline or when the class's `__semantics__` drifted from the index; else the dirty ones plus those whose tags do not yet cover them."""
    if dirty is not None and current is not None and not semantics_drifted(m_idx, m_entry, resolver, py_path, current):
        return [d for d in entries.values() if d.name in dirty or not current <= set(d.semantic_tags or [])]
    return list(entries.values())


def _sync_one(store_path, doc, m_entry, root, resolver, py_path, report, new_tags: set) -> None:
    if not _readable(root, d_path := root / doc.path, report):
        return
    before = list(doc.semantic_tags)
    rec = sync_doc_shard(store_path, doc, d_path, m_entry, resolver, py_path, report)
    new_tags.update(rec.tags)
    if doc.semantic_tags != before:
        save_document_shard(documents_shard_path(store_path, m_entry.name, doc.name), doc)
        documents_hash.note(store_path, m_entry.name, doc)


def _readable(root: Path, d_path: Path, report) -> bool:
    """Whether to read it: not when missing (counted), nor when `source_read` refuses it (a
    symlink, or a path out of the root, which `stores check` and `stores update` name)."""
    if unreadable_reason(root, d_path) is not None:
        return False
    report.docs_skipped_missing += 0 if d_path.exists() else 1
    return d_path.exists()


def rebuild_semantic_indexes(store_path: Path, project_root: Path, resolve_model_ref, pythonpath: str | None = None, report: RebuildReport | None = None) -> RebuildReport:
    report = report or RebuildReport()
    new_tags: set[str] = set()
    for m in load_store_index(store_path).models:
        _sync_model(store_path, m, project_root, resolve_model_ref, pythonpath, report, new_tags)
    sync_semantic_dag(store_path, new_tags)
    return report


def _about_terms(breadcrumbs: list[str], semantic_tags: list[str]) -> list[str]:
    seen, terms = set(), []
    for b in breadcrumbs:
        if (r := b.strip()) and r not in seen: seen.add(r); terms.append(r)
        if (n := _slugify(r).replace("-", " ").strip()) and n not in seen: seen.add(n); terms.append(n)
    for tag in semantic_tags:
        if tag not in seen: seen.add(tag); terms.append(tag)
    return terms


def add_semantic_equivalence(store_path: Path, local_tag: str, global_tag: str) -> None:
    """Adds a semantic equivalence mapping to the store DAG."""
    dag = load_semantic_dag(store_path)
    mapped = set(dag.equivalences.get(local_tag, []))
    mapped.add(global_tag)
    dag.equivalences[local_tag] = sorted(mapped)
    save_semantic_dag(store_path, dag)
