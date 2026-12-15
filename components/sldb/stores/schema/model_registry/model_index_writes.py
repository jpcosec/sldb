"""Write the indexes of a newly registered model and of a reindexed one."""

from __future__ import annotations

from pathlib import Path
from sldb.stores.schema.model_registry.model_lineage import model_base_names, model_family
from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.stores.declaration_sync import declare_model
from sldb.store import documents_hash
from sldb.models.provenance_block import index_block
from sldb.store.hashing import hash_documents_index, hash_fields_with_map, hash_text
from sldb.store.model_node import stamp_model_node
from sldb.store.io import save_documents_index, save_models_index, store_lock
from sldb.store.models.documents_index import DocumentsIndex
from sldb.store.models.model_entry import ModelEntry
from sldb.store.models.models_index import ModelsIndex
from sldb.store.models.store_index import StoreIndex
from sldb.store.ops import cascade_store_hash
from sldb.store.derived_rebuild import rebuild_derived_indexes
from sldb.store.semantic_tags import flatten_model_semantics
from sldb.store.source_guard import aggregate_text


def relative_model_path(path: Path, root: Path) -> str:
    """Model source path relative to the project root when inside it, else absolute."""
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path.resolve())


def write_new_model_indexes(sp: Path, root: Path, idx: StoreIndex, model_type: type, model_ref: str, m_path: str, mi_rel: str, di_rel: str, canonical: bool, pythonpath: str | None) -> ModelsIndex:
    """Register a model: empty documents index, models index, store entry, semantic rebuild.

    The roster hash starts as hash_documents_index of the empty index, not "" -- an unhashed
    empty string fails `stores check` until `models update` runs.
    """
    with store_lock(sp):
        save_documents_index(root / di_rel, DocumentsIndex())
        mi = _fresh_models_index(model_type, model_ref, m_path, di_rel, canonical)
        save_models_index(root / mi_rel, mi)
        entry = ModelEntry(name=mi.name, model_ref=model_ref, path=m_path, models_index=mi_rel, version=1, family=mi.family, semantics=mi.semantics)
        idx.models.append(entry)
        rebuild_derived_indexes(sp, root, resolve_model_ref, pythonpath)
        cascade_store_hash(sp, root, idx)
        declare_model(sp, root, entry)
    return mi


def _fresh_models_index(model_type: type, model_ref: str, m_path: str, di_rel: str, canonical: bool) -> ModelsIndex:
    """A newly registered model's index, its node already stamped from both children."""
    mi = ModelsIndex(name=model_type.__name__, model_ref=model_ref, path=m_path, documents_index=di_rel, version=1, canonical=canonical, family=model_family(model_type), semantics=flatten_model_semantics(model_type), base_models=model_base_names(model_type))
    stamp_model_node(mi, hash_documents_index(DocumentsIndex()), model_type)
    return mi


def rehash_documents(root: Path, d_idx: DocumentsIndex, model_type: type) -> None:
    """Recompute every document's content and field hashes from its Markdown file.

    A document that no longer extracts gets an empty field hash, which `stores check`
    reports; the broad catch keeps one bad document from aborting the whole reindex. A path the
    read guard refuses (outside the root, or a symlink) is warned and keeps its hashes.
    """
    for doc in d_idx.documents:
        if (text := aggregate_text(root, root / doc.path, f"{model_type.__name__}:{doc.name}")) is None:
            continue
        doc.hash_c = hash_text(text)
        doc.provenance = index_block(text)
        try:
            doc.hash_d, doc.field_hashes = hash_fields_with_map(model_type, text)
        except Exception:
            doc.hash_d, doc.field_hashes = "", {}


def save_reindexed_model(sp: Path, root: Path, idx: StoreIndex, m_entry: ModelEntry, m_idx: ModelsIndex, d_idx: DocumentsIndex, bump_version: bool, pythonpath: str | None, model_type: type | None = None) -> None:
    """Persist a reindexed model's indexes (bumping its version if asked) and rebuild derived indexes."""
    with store_lock(sp):
        save_documents_index(root / m_idx.documents_index, d_idx)
        if bump_version:
            _bump_version(m_idx, m_entry)
        _stamp_reindexed(m_idx, m_entry, d_idx, model_type)
        save_models_index(root / m_entry.models_index, m_idx)
        documents_hash.invalidate(sp, m_entry.name)  # a full scan moved source/content hashes
        rebuild_derived_indexes(sp, root, resolve_model_ref, pythonpath)
        cascade_store_hash(sp, root, idx)


def _stamp_reindexed(m_idx: ModelsIndex, m_entry: ModelEntry, d_idx: DocumentsIndex, model_type: type | None) -> None:
    """Stamp the model node, refresh semantics and the documents count."""
    stamp_model_node(m_idx, hash_documents_index(d_idx), model_type, entry=m_entry)
    if model_type is not None:
        m_idx.semantics = flatten_model_semantics(model_type)
        m_entry.semantics = m_idx.semantics
    m_idx.documents_count = len(d_idx.documents)


def _bump_version(m_idx: ModelsIndex, m_entry: ModelEntry) -> None:
    """Increase the model's contract version in both its models index and its store entry."""
    m_idx.version += 1
    m_entry.version = m_idx.version
