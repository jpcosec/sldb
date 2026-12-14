"""`validate` and `transitions_apply`: findings by scope, and taking one declared transition."""

from __future__ import annotations

from typing import Any
import sldb.api as api

from .envelope import conflict, doc_ref, export_id, missing, require, slash, usage
from .finding_rows import finding_row, store_findings


def _edges_findings(ctx: Any, target: Any) -> list[dict[str, Any]]:
    report = api.check_edges(ctx.store_path)
    return [{"code": "edges/invalid", "severity": "error", "subject": str(target or "store"), "message": str(e)} for e in report.errors]


def _doc_findings(ctx: Any, request: dict[str, Any], target: Any) -> list[dict[str, Any]]:
    doc = target or (export_id(doc_ref(request)) if request.get("doc") else None)
    return [finding_row(f) for f in api.rules_check(ctx.store_path, subject=doc)]


def _model_findings(ctx: Any, target: Any) -> list[dict[str, Any]]:
    if not target:
        raise usage("`validate` with scope `model` needs `target`")
    if not api.is_model_registered(ctx.store_path, str(target)):
        raise missing(f"the store registers no model named {target!r}", {"model": target})
    try:
        api.describe_model(ctx.store_path, str(target), pythonpath=str(ctx.project_root))
    except Exception as error:
        return [{"code": "model/invalid", "severity": "error", "subject": str(target), "message": str(error)}]
    return [finding_row(f) for f in api.rules_check(ctx.store_path) if str(getattr(f, "subject", "")).startswith(f"{target}:")]


def _store_scope(ctx: Any, target: Any) -> list[dict[str, Any]]:
    return store_findings(ctx)


def _roundtrip_findings(ctx: Any, request: dict[str, Any]) -> list[dict[str, Any]]:
    doc = doc_ref(request) if request.get("doc") else None
    if doc is None:
        raise usage("`validate` with scope `roundtrip` needs `doc`")
    payload = dict(api.runtime_document(ctx.store_path, None, slash(doc)).payload)
    report = api.render_model_with_roundtrip(doc[0], payload, store_path=ctx.store_path, pythonpath=str(ctx.project_root))
    differs = [{"code": "roundtrip/differs", "severity": "error", "subject": export_id(doc), "message": "rendering does not extract back unchanged", "expected": report["differences"]}]
    return [] if report["ok"] else differs


def _scope_findings(ctx: Any, request: dict[str, Any], scope_name: str, target: Any) -> list[dict[str, Any]]:
    handlers = {"edges": lambda: _edges_findings(ctx, target), "store": lambda: _store_scope(ctx, target), "doc": lambda: _doc_findings(ctx, request, target), "model": lambda: _model_findings(ctx, target), "roundtrip": lambda: _roundtrip_findings(ctx, request)}
    handler = handlers.get(scope_name)
    if handler is None:
        raise usage(f"`scope` is doc|model|edges|store|roundtrip, not {scope_name!r}", {"scope": scope_name})
    return handler()


def validate(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Findings with their explanation, by scope: doc, model, edges, store or roundtrip."""
    scope_name = request.get("scope") or "store"
    target = request.get("target")
    return {"findings": _scope_findings(ctx, request, scope_name, target), "scope": scope_name, "target": target}


def transitions_apply(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Take one declared transition of a document, guarded by `expected_version` when given."""
    require(request, "from")
    doc_text = str(request["from"])
    slash_ref = doc_text.replace(":", "/", 1) if ":" in doc_text and "/" not in doc_text else doc_text
    if request.get("expected_version") is not None:
        current = api.serialize_document(api.runtime_document(ctx.store_path, None, slash_ref))["version"]
        if current != request["expected_version"]:
            raise conflict(f"{doc_text} changed: expected {request['expected_version']!r}, found {current!r}", {"doc": doc_text})
    taken = api.take_transition(ctx.store_path, slash_ref, relation=request.get("edge") or request.get("relation"), note=request.get("note"), actor=ctx.actor)
    data = taken.model_dump(mode="json")
    return {"taken": bool(data.get("taken")), "effects": data.get("effects"), "findings": [finding_row(f) if hasattr(f, "as_dict") else f for f in (data.get("findings") or [])], "document": data.get("document"), "source": data.get("source"), "target": data.get("target"), "alerts": data.get("alerts") or []}
