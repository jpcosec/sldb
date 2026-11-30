"""The registered models of a store as rows: what `GET /models` and graph_ui list."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.store.io import load_documents_index, load_models_index, load_store_index


def models_catalog(store_path: Path, project_root: Path) -> list[dict[str, Any]]:
    """One row per registered model, sorted by name: name, ref, path, version, canonical,
    family, semantics and how many documents it tracks."""
    index = load_store_index(store_path)
    return [_row(entry, project_root) for entry in sorted(index.models, key=lambda m: m.name)]


def _row(entry: Any, root: Path) -> dict[str, Any]:
    m_idx = load_models_index(root / entry.models_index)
    d_idx = load_documents_index(root / m_idx.documents_index)
    return {"name": entry.name, "model_ref": entry.model_ref, "path": entry.path, "version": m_idx.version,
            "canonical": getattr(m_idx, "canonical", False), "family": getattr(m_idx, "family", None),
            "semantics": list(getattr(m_idx, "semantics", [])), "documents": len(d_idx.documents)}
