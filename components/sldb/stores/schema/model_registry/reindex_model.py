"""Recompute a registered model's document hashes after its class or documents changed."""

from __future__ import annotations

import inspect
from pathlib import Path

from sldb.stores.schema.model_registry.model_index_writes import relative_model_path, rehash_documents, save_reindexed_model
from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.stores.schema.model_registry.model_registration import ModelRegistration
from sldb.stores.open_store import open_store
from sldb.core.exceptions import SLDBModelError
from sldb.store.io import load_documents_index, load_models_index, load_store_index
from sldb.store.models.model_entry import ModelEntry
from sldb.store.models.store_index import StoreIndex


def reindex_model(store: str | Path | None, model_name: str, pythonpath: str | None = None, bump_version: bool = False, model_ref: str | None = None) -> ModelRegistration:
    """Rehash every document of a model and rebuild the store's derived indexes.

    Args:
        store: The store holding the model (path, alias, or None to discover it).
        model_name: Registered model name.
        pythonpath: Directory to import the model module from.
        bump_version: Increase the model's contract version (done when a draft is promoted).
        model_ref: Re-point the model to this reference first (its declaration moved it to
            another class of the same name); its documents are kept.

    Returns:
        The model's registry record after the reindex.

    Raises:
        SLDBModelError: When the model is not registered or cannot be imported.
    """
    location = open_store(store)
    idx = load_store_index(location.store_path)
    m_entry = _model_entry(idx, model_name)
    m_idx = load_models_index(location.project_root / m_entry.models_index)
    d_idx = load_documents_index(location.project_root / m_idx.documents_index)
    if model_ref and model_ref != m_entry.model_ref:
        _repoint(location.project_root, m_entry, m_idx, model_ref, pythonpath)
    _rehash(location, idx, m_entry, m_idx, d_idx, pythonpath, bump_version)
    return ModelRegistration(name=m_entry.name, model_ref=m_entry.model_ref, path=m_entry.path, version=m_idx.version)


def _rehash(location, idx: StoreIndex, m_entry: ModelEntry, m_idx, d_idx, pythonpath: str | None, bump_version: bool) -> None:
    model_type = resolve_model_ref(m_entry.model_ref, pythonpath)
    rehash_documents(location.project_root, d_idx, model_type)
    save_reindexed_model(location.store_path, location.project_root, idx, m_entry, m_idx, d_idx, bump_version, pythonpath, model_type=model_type)


def _repoint(root: Path, m_entry: ModelEntry, m_idx, model_ref: str, pythonpath: str | None) -> None:
    """Point the model's registry entry and index at `model_ref` and at the file its class lives in."""
    path = relative_model_path(Path(inspect.getfile(resolve_model_ref(model_ref, pythonpath))), root)
    m_entry.model_ref = m_idx.model_ref = model_ref
    m_entry.path = m_idx.path = path


def _model_entry(idx: StoreIndex, model_name: str) -> ModelEntry:
    """The registry entry of a model name."""
    m_entry = next((m for m in idx.models if m.name == model_name), None)
    if not m_entry:
        raise SLDBModelError(f"Model '{model_name}' not found.")
    return m_entry
