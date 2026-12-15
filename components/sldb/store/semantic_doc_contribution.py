"""One document's semantic shard (PLAN 15 capa 5): the shard itself, keyed by `source_hash`, is
now the cache — a document whose `source_hash` matches what its shard already says is left
untouched; a new or changed one is extracted and its shard (re)written, on its own, no other
document's shard is read or rewritten.

A model whose class does not import here (deleted, or its package absent) is skipped and named
in `report.models_unresolved`: the document keeps the tags its shard already had, if any, so a
rebuild never fails on a model nobody is reading."""

from __future__ import annotations

from sldb.store.exceptions import SLDBModelError
from sldb.store.codec import StoreCodec, default_codec
from sldb.store.io.shards import load_semantic_shard, save_semantic_shard
from sldb.store.layout import semantic_shard_path
from sldb.store.models import SemanticDocumentRecord
from sldb.store.semantic_doc_tags import tags_of as _tags_of
from sldb.store.semantic_tags import flatten_model_semantics


def process_doc(doc, doc_path, model_type, m_name, report, codec: StoreCodec = default_codec) -> SemanticDocumentRecord:
    report.docs_processed += 1
    doc.semantic_tags = list(_tags_of(doc, doc_path, model_type, m_name, codec))
    return SemanticDocumentRecord(model=m_name, path=doc.path, tags=doc.semantic_tags, source_hash=doc.source_hash)


def sync_doc_shard(store_path, doc, d_path, m_entry, resolver, py_path, report) -> SemanticDocumentRecord:
    """This document's semantic shard, current: reused untouched when its `source_hash` already
    matches what the shard on disk carries and the tags it carries still cover the model's
    current `__semantics__`, (re)extracted and (re)written otherwise. A semantics added to the
    class is not in the shard's tags, and the text not having moved must not keep it out."""
    path = semantic_shard_path(store_path, m_entry.name, doc.name)
    cached = load_semantic_shard(path)
    model_type = _resolve(resolver, m_entry.model_ref, py_path)
    if _reusable(cached, doc, model_type):
        doc.semantic_tags = list(cached.tags)
        return cached
    if model_type is None:
        return _unresolved(doc, m_entry.name, cached, report)
    return _extract(path, doc, d_path, model_type, m_entry.name, report)


def _extract(path, doc, d_path, model_type, m_name, report) -> SemanticDocumentRecord:
    rec = process_doc(doc, d_path, model_type, m_name, report)
    save_semantic_shard(path, rec)
    return rec


def current_semantics(m_entry, resolver, py_path) -> set[str] | None:
    """The model's flattened `__semantics__` as the class declares it now; None when it does not import."""
    model_type = _resolve(resolver, m_entry.model_ref, py_path)
    return None if model_type is None else set(flatten_model_semantics(model_type))


def semantics_drifted(m_idx, m_entry, resolver, py_path, current: set[str] | None = None) -> bool:
    """Whether the class's `__semantics__` no longer matches what the models index recorded."""
    if current is None:
        current = current_semantics(m_entry, resolver, py_path)
    return current is not None and current != set(m_idx.semantics or [])


def _reusable(cached, doc, model_type) -> bool:
    """Whether the shard on disk may stand: same text, and its tags cover the model's semantics."""
    return cached is not None and cached.source_hash == doc.source_hash and (model_type is None or _covers(model_type, cached.tags))


def _covers(model_type, tags) -> bool:
    """Whether `tags` already carries every tag the model's `__semantics__` flattens to."""
    return set(flatten_model_semantics(model_type)) <= set(tags or [])


def _resolve(resolver, model_ref: str, py_path):
    try:
        return resolver(model_ref, py_path)
    except SLDBModelError:
        return None


def _unresolved(doc, m_name: str, cached: SemanticDocumentRecord | None, report) -> SemanticDocumentRecord:
    """The document's last known tags, unchanged and unwritten; the model named once."""
    if m_name not in report.models_unresolved:
        report.models_unresolved.append(m_name)
    tags = list(cached.tags) if cached is not None else list(doc.semantic_tags)
    return SemanticDocumentRecord(model=m_name, path=doc.path, tags=tags, source_hash=doc.source_hash)
