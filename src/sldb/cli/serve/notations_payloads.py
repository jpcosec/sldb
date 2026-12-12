"""Payload builders for the `/notations*` routes of sldb serve."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any, Callable

from sldb.api import load_runtime_documents, resolve_documents, resolve_view
from sldb.api.notations.notation_listing import list_notations
from sldb.api.notations.projection_filters import is_selected
from sldb.cli.serve.params import query_params, require_param
from sldb.cli.serve.responses import read_json_body

JsonDict = dict[str, Any]


def attempt(call: Callable[[], JsonDict]) -> tuple[JsonDict, int]:
    """`({"ok": True, **call()}, 200)`, or a 400 error payload if the call raises."""
    try:
        return {"ok": True, **call()}, 200
    except Exception as exc:
        return {"ok": False, "error": str(exc)}, 400


# ── Cobertura de atomos de cada spec o vista ──────────────────────────────────
#
# Una spec declara sus atomos en los `atom_refs` de sus `SpecNodeDoc` (y una
# entrada cualquiera en `atoms:`/`atom_refs:` de su payload); una vista, en los
# de los `SpecNodeDoc` que selecciona (o los de las specs que selecciona). La
# cobertura de una entrada es `{covered, total}`: cuantas de esas referencias
# existen entre los documentos del store. Sin atomos declarados es `null`.

_SPEC_MODEL = "SpecDoc"
_SPEC_NODE_MODEL = "SpecNodeDoc"


def _store_documents(store_path: Path, pythonpath: str) -> list[Any]:
    """Los documentos del store, o `[]` si no se puede leer (el listado no se cae)."""
    try:
        return list(load_runtime_documents(Path(store_path), pythonpath, include_linked=False))
    except Exception:
        return []


def _declared_atoms(payload: Any) -> set[str]:
    """Las referencias a atomos que un payload declara (`atoms:`/`atom_refs:`)."""
    if not isinstance(payload, dict):
        return set()
    refs = set()
    for key in ("atoms", "atom_refs"):
        for value in payload.get(key) or []:
            if isinstance(value, str) and value.strip():
                refs.add(value.strip())
    return refs


def _existing_refs(documents: list[Any]) -> set[str]:
    """`Modelo:nombre`, el nombre y el `id:` de cada documento del store."""
    refs = set()
    for doc in documents:
        refs.add(f"{doc.model_name}:{doc.name}")
        refs.add(str(doc.name))
        doc_id = (doc.payload or {}).get("id")
        if isinstance(doc_id, str) and doc_id:
            refs.add(doc_id)
            refs.add(f"{doc.model_name}:{doc_id}")
    return refs


def _coverage(declared: set[str], existing: set[str]) -> JsonDict | None:
    """`{covered, total}` de las referencias declaradas que existen; `None` si no hay ninguna."""
    if not declared:
        return None
    return {"covered": sum(1 for ref in declared if ref in existing), "total": len(declared)}


def _spec_atom_refs(spec_doc: Any, documents: list[Any]) -> set[str]:
    """Los atomos de una spec: los de sus `SpecNodeDoc` (por `nodes` o por su campo `spec`)."""
    payload = spec_doc.payload or {}
    refs = _declared_atoms(payload)
    listed = {value.strip() for value in payload.get("nodes") or [] if isinstance(value, str)}
    for doc in documents:
        if doc.model_name != _SPEC_NODE_MODEL:
            continue
        node_payload = doc.payload or {}
        if f"{_SPEC_NODE_MODEL}:{doc.name}" in listed or str(node_payload.get("spec") or "") == f"{_SPEC_MODEL}:{spec_doc.name}":
            refs |= _declared_atoms(node_payload)
    return refs


def _view_entries(payload: Any) -> list[dict[str, str]]:
    """Las entradas `{model, where}` de una vista: sus `nodes`, o el `select` de sus secciones."""
    if not isinstance(payload, dict):
        return []
    nodes = payload.get("nodes")
    if isinstance(nodes, list) and nodes:
        return [{"model": str(e["model"]), "where": str(e.get("where") or "")}
                for e in nodes if isinstance(e, dict) and e.get("model")]
    entries = []
    for section in payload.get("sections") or []:
        select = section.get("select") if isinstance(section, dict) else None
        if isinstance(select, dict) and select.get("model"):
            where = str(select.get("where") or "")
            entries.append({"model": str(select["model"]), "where": "" if "{" in where else where})
    return entries


def _view_atom_refs(payload: Any, documents: list[Any]) -> set[str]:
    """Los atomos de una vista: los de los `SpecNodeDoc` (o las specs) que selecciona."""
    refs = _declared_atoms(payload)
    entries = _view_entries(payload)
    if not entries:
        return refs
    for doc in documents:
        try:
            selected = is_selected(doc, entries)
        except Exception:
            continue
        if not selected:
            continue
        if doc.model_name == _SPEC_NODE_MODEL:
            refs |= _declared_atoms(doc.payload)
        elif doc.model_name == _SPEC_MODEL:
            refs |= _spec_atom_refs(doc, documents)
    return refs


def specs_with_coverage(store_path: Path, pythonpath: str) -> list[JsonDict]:
    """`[{ref, coverage}]` de las specs del store, por nombre."""
    documents = _store_documents(store_path, pythonpath)
    existing = _existing_refs(documents)
    return [
        {"ref": f"{_SPEC_MODEL}:{doc.name}", "coverage": _coverage(_spec_atom_refs(doc, documents), existing)}
        for doc in sorted((d for d in documents if d.model_name == _SPEC_MODEL), key=lambda d: d.name)
    ]


def views_with_coverage(views: list[JsonDict], store_path: Path, pythonpath: str) -> list[JsonDict]:
    """Las entradas del listado de vistas, cada una con su `coverage` de atomos."""
    documents = _store_documents(store_path, pythonpath)
    existing = _existing_refs(documents)
    return [{**view, "coverage": _coverage(_view_atom_refs(view.get("payload"), documents), existing)} for view in views]


def list_notations_payload(handler: BaseHTTPRequestHandler, store_path: Path, pythonpath: str) -> tuple[JsonDict, int]:
    """Builtin notations and palettes plus the notations and specs in the store."""
    return {"ok": True, **list_notations(store_path, pythonpath), "specs": specs_with_coverage(store_path, pythonpath)}, 200


def view_spec_payload(handler: BaseHTTPRequestHandler, store_path: Path, pythonpath: str) -> tuple[JsonDict, int]:
    """The resolved view of the `spec` query parameter."""
    params = query_params(handler)
    spec, error = require_param(params, "spec")
    if error is not None:
        return error, 400
    strict = str(params.get("strict", "")).strip().lower() in ("1", "true", "yes")
    return attempt(lambda: resolve_view(store_path, spec, pythonpath=pythonpath, strict=strict))


def _resolve(store_path: Path, notation: str, doc_refs: list, body: JsonDict, pythonpath: str) -> tuple[JsonDict, int]:
    """Resolve the documents of the request body under the notation."""
    relation_refs = body.get("relations") or body.get("relation_refs")
    spec_style = body.get("spec_style") or body.get("style")
    return attempt(lambda: resolve_documents(
        store_path, notation, doc_refs, relation_refs=relation_refs, spec_style=spec_style, pythonpath=pythonpath
    ))


def resolve_documents_payload(handler: BaseHTTPRequestHandler, store_path: Path, pythonpath: str) -> tuple[JsonDict, int]:
    """Documents of the request body styled with a notation."""
    body = read_json_body(handler)
    notation = body.get("notation")
    doc_refs = body.get("docs") or body.get("doc_refs")
    if not notation or not isinstance(doc_refs, list):
        return {"ok": False, "error": "Body must contain 'notation' and 'docs' (or 'doc_refs') list"}, 400
    return _resolve(store_path, notation, doc_refs, body, pythonpath)
