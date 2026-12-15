"""Atom coverage of the views, for the `/views*` routes."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.views.notations.projection_filters import is_selected
from sldb.cli.serve.atom_coverage import SPEC_MODEL, SPEC_NODE_MODEL, JsonDict, coverage_of, declared_atoms, existing_refs, store_documents
from sldb.cli.serve.spec_atom_coverage import spec_atom_refs


def _view_entries(payload: Any) -> list[dict[str, str]]:
    """Las entradas `{model, where}` de una vista: sus `nodes`, o el `select` de sus secciones."""
    if not isinstance(payload, dict):
        return []
    nodes = payload.get("nodes")
    if isinstance(nodes, list) and nodes:
        return _node_entries(nodes)
    return _section_entries(payload)


def _node_entries(nodes: list) -> list[dict[str, str]]:
    return [{"model": str(e["model"]), "where": str(e.get("where") or "")}
            for e in nodes if isinstance(e, dict) and e.get("model")]


def _section_entries(payload: dict) -> list[dict[str, str]]:
    entries = []
    for section in payload.get("sections") or []:
        select = section.get("select") if isinstance(section, dict) else None
        if isinstance(select, dict) and select.get("model"):
            where = str(select.get("where") or "")
            entries.append({"model": str(select["model"]), "where": "" if "{" in where else where})
    return entries


def _selected_refs(doc: Any, documents: list[Any], entries: list[dict[str, str]]) -> set[str]:
    """Los atomos que un documento seleccionado por la vista aporta; ninguno si no selecciona."""
    try:
        if not is_selected(doc, entries):
            return set()
    except Exception:
        return set()
    if doc.model_name == SPEC_NODE_MODEL:
        return declared_atoms(doc.payload)
    if doc.model_name == SPEC_MODEL:
        return spec_atom_refs(doc, documents)
    return set()


def _view_atom_refs(payload: Any, documents: list[Any]) -> set[str]:
    """Los atomos de una vista: los de los `SpecNodeDoc` (o las specs) que selecciona."""
    refs = declared_atoms(payload)
    entries = _view_entries(payload)
    if not entries:
        return refs
    for doc in documents:
        refs |= _selected_refs(doc, documents, entries)
    return refs


def views_with_coverage(views: list[JsonDict], store_path: Path, pythonpath: str) -> list[JsonDict]:
    """Las entradas del listado de vistas, cada una con su `coverage` de atomos."""
    documents = store_documents(store_path, pythonpath)
    existing = existing_refs(documents)
    return [{**view, "coverage": coverage_of(_view_atom_refs(view.get("payload"), documents), existing)} for view in views]
