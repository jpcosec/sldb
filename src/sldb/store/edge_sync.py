"""Bringing one model's edges shards current (mirror of section_sync): skipped whole when the
model's cache key has not moved; otherwise the model's own shard is rebuilt, every dirty
document's shard synced (`edge_doc_contribution.sync_doc_shard`) and the shards of documents
no longer tracked pruned."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from sldb.store import built_cache, documents_hash
from sldb.store.edge_doc_contribution import sync_doc_shard
from sldb.store.edge_index.cache_keys import edge_cache_key, edge_shard_version
from sldb.store.edge_index.edge_rebuild_report import EdgeRebuildReport
from sldb.store.edge_index.model_contribution import build_model_edges
from sldb.store.io import load_models_index
from sldb.store.io.shards import prune_shards, save_edges_shard
from sldb.store.layout import edges_model_shard_path, edges_shards_dir
from sldb.store.model_contract import contract_signature, projected_fields

DocBuilder = Callable[[Any, Any, Any], Any]
#: Appended to the contract a model's walk is cached under: a store walked before shards carried
#: `source_stat` has its documents compared once more, so each reused shard is stamped with its
#: file's stat (SEGURIDAD live_stale) without moving any shard's version or contract.
_STAT_BASELINE = "|source_stat"


def process_model_edges(m_entry, root: Path, report: EdgeRebuildReport, store_path: Path, model_type: Callable[[], Any], build_doc_edges: DocBuilder, full: bool = False) -> None:
    """One model's shards, current. `model_type` imports the class only if the model is walked;
    `build_doc_edges(m_entry, model_type, doc)` is edge_rebuild's own document builder; `full`
    compares every document's shard whatever the caches say."""
    m_idx = load_models_index(root / m_entry.models_index)
    key, model_shard = edge_cache_key(m_idx), edges_model_shard_path(store_path, m_entry.name)
    wiped = full or _untrusted(store_path, m_entry.name, m_idx.contract_hash, model_shard)
    if not wiped and built_cache.get(store_path, "edges_shards", m_entry.name, key) is not None:
        return
    report.models_walked += 1
    resolved = model_type()
    save_edges_shard(model_shard, build_model_edges(m_idx, resolved).model_copy(update={"edges_version": edge_shard_version(), "projected_fields": projected_fields(resolved)}))
    _sync_model_docs(store_path, m_entry, root, report, lambda doc: build_doc_edges(m_entry, resolved, doc), wiped, (m_idx.contract_hash, contract_signature(resolved)))
    built_cache.put(store_path, "edges_shards", m_entry.name, key, m_idx.contract_hash + _STAT_BASELINE)


def _untrusted(store_path: Path, model: str, contract: str, model_shard: Path) -> bool:
    """No shards to trust (neither the cache key nor the dirty set): none were written, or they
    were under another contract, which moves every document's edges without moving its hashes."""
    from sldb.store.io.shards import shard_exists

    return not shard_exists(model_shard) or built_cache.get_stale(store_path, "edges_shards", model) != contract + _STAT_BASELINE


def _sync_model_docs(store_path: Path, m_entry, root: Path, report: EdgeRebuildReport, build_one, every: bool, contract: tuple[str, str] = ("", "")) -> None:
    """PLAN 15 capa 8, as sections does it: every document's file is cheaply checked to exist,
    but only one in the dirty set (or every one, with no trustworthy baseline) has its shard
    opened and compared."""
    entries = documents_hash.entries_of(store_path, m_entry.name)
    dirty = None if every else documents_hash.dirty_names(store_path, m_entry.name, "edges")
    current = {doc.name for doc in entries if _sync_one(store_path, doc, m_entry, root, report, build_one, dirty is None or doc.name in dirty, contract)}
    prune_shards(edges_shards_dir(store_path, m_entry.name), current)
    documents_hash.clear_dirty(store_path, m_entry.name, "edges")


def _sync_one(store_path: Path, doc, m_entry, root: Path, report: EdgeRebuildReport, build_one, do_sync: bool, contract: tuple[str, str]) -> bool:
    if not (root / doc.path).exists():
        report.docs_skipped_missing += 1
        return False
    if do_sync:
        sync_doc_shard(store_path, doc, m_entry, report, build_one, *contract)
    return True
