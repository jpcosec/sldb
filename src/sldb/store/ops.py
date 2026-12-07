from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, Iterable

from sldb.store import documents_hash
from sldb.store.hashing import hash_fields_with_map, hash_models_layer, hash_text
from sldb.store.model_node import stamp_model_node
from sldb.store.io import (
    load_models_index, save_models_index, save_store_index, store_lock,
)
from sldb.store.io.shards import load_document_shard, save_document_shard
from sldb.store.layout import documents_shard_path
from sldb.store.models import DocumentEntry, StoreIndex
from sldb.store.runtime_codec import index_block
from sldb.store.edge_rebuild import rebuild_edges_indexes
from sldb.store.section_rebuild import rebuild_sections_indexes
from sldb.store.semantic import rebuild_semantic_indexes
from sldb.store.source_read import read_source_text


class StoreOperations:
    """Operations for the SLDB store."""

    @staticmethod
    def track(store_path: Path, project_root: Path, store_index: StoreIndex, model_type: type, model_entry: Any, doc_path: Path, doc_name: str, resolve_model_ref: Callable, pythonpath: str | None = None, force: bool = False, defer_derived: bool = False) -> None:
        """With `force`, a document already tracked at the same path is re-indexed from the file."""
        rel = _get_rel(doc_path, project_root)
        StoreOperations._pre_check(store_path, rel, model_entry, doc_name, force)
        txt = read_source_text(doc_path)  # O_NOFOLLOW; `track_document_file` refused a symlink or an escape first
        with store_lock(store_path):
            StoreOperations._pre_check(store_path, rel, model_entry, doc_name, force)
            StoreOperations._do_track(store_path, project_root, store_index, model_type, model_entry, doc_name, rel, txt, resolve_model_ref, pythonpath, defer_derived=defer_derived)

    @staticmethod
    def _pre_check(store_path, rel_path, model_entry, doc_name, force=False):
        """Refuse a document already tracked, unless `force` and its shard names the same path."""
        from sldb.store.exceptions import SLDBStoreError
        tracked = load_document_shard(documents_shard_path(store_path, model_entry.name, doc_name))
        if tracked is not None and not force:
            raise SLDBStoreError(f"Doc '{doc_name}' already tracked.")
        if tracked is not None and tracked.path != rel_path:
            raise SLDBStoreError(f"Doc '{doc_name}' already tracked at '{tracked.path}', not '{rel_path}'; use move.")

    @staticmethod
    def _do_track(store_path, root, st_idx, m_type, m_entry, d_name, rel_path, text, res_ref, py_path, defer_derived: bool = False):
        content_hash, field_hashes = _safe_hashes(m_type, text)
        entry = DocumentEntry(name=d_name, path=rel_path, hash_c=hash_text(text), hash_d=content_hash, field_hashes=field_hashes, provenance=index_block(text))
        save_document_shard(documents_shard_path(store_path, m_entry.name, d_name), entry)
        documents_hash.note(store_path, m_entry.name, entry)
        if defer_derived:
            return
        _update_model_summary(store_path, root, m_entry, m_type)
        rebuild_semantic_indexes(store_path, root, res_ref, py_path)
        rebuild_sections_indexes(store_path, root, res_ref, py_path)
        rebuild_edges_indexes(store_path, root, res_ref, py_path)
        cascade_store_hash(store_path, root, st_idx)


def _update_model_summary(store_path: Path, root: Path, m_entry: Any, model_type: Any = None) -> None:
    """The model node and its children, from the operation's own child-hash map — no re-read
    of every document shard (PLAN 15 capa 7)."""
    m_idx = load_models_index(root / m_entry.models_index)
    stamp_model_node(m_idx, documents_hash.roster_hash_of(store_path, m_entry.name), model_type)
    m_idx.documents_count = documents_hash.count_of(store_path, m_entry.name)
    save_models_index(root / m_entry.models_index, m_idx)


def flush_deferred_indexes(
    store_path: Path,
    root: Path,
    models: Iterable[tuple[Any, type | None]],
    resolve_model_ref: Callable,
    pythonpath: str | None = None,
) -> None:
    """Update model summaries and rebuild semantic, sections and edges indexes once."""
    from sldb.store.io import load_store_index

    with store_lock(store_path):
        for m_entry, m_type in models:
            _update_model_summary(store_path, root, m_entry, m_type)
        rebuild_semantic_indexes(store_path, root, resolve_model_ref, pythonpath)
        rebuild_sections_indexes(store_path, root, resolve_model_ref, pythonpath)
        rebuild_edges_indexes(store_path, root, resolve_model_ref, pythonpath)
        cascade_store_hash(store_path, root, load_store_index(store_path))


def track_document(store_path: Path, project_root: Path, store_index: StoreIndex, model_type: type, model_entry: Any, doc_path: Path, doc_name: str, resolve_model_ref: Callable, pythonpath: str | None = None, force: bool = False, defer_derived: bool = False) -> None:
    """Track a document in the store and update hashes; with `force`, re-index one already tracked at the same path."""
    StoreOperations.track(store_path, project_root, store_index, model_type, model_entry, doc_path, doc_name, resolve_model_ref, pythonpath, force, defer_derived=defer_derived)

def cascade_store_hash(store_path: Path, project_root: Path, store_index: StoreIndex) -> None:
    """Recompute the Merkle root from every model node and persist it."""
    indices = [load_models_index(project_root / m.models_index) for m in store_index.models]
    store_index.store_hash = hash_models_layer(indices)
    save_store_index(store_path, store_index)


cascade_hash_a = cascade_store_hash   # deprecated alias

def _get_rel(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)

def _safe_hash(model_type: type, text: str) -> str:
    return _safe_hashes(model_type, text)[0]


def _safe_hashes(model_type: type, text: str) -> tuple[str, dict[str, str]]:
    """A document's `content_hash` and per-field map, or empties when it no longer extracts.

    An empty map means "could not be computed", never "no fields": a consumer comparing
    against it has to fall back to the whole document.
    """
    try:
        return hash_fields_with_map(model_type, text)
    except Exception:
        return "", {}
