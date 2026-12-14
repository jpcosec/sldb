"""Models and ontología, comprobar, transitar y anclas: `models_*`, `validate`, `transitions_apply`, `anchors_*`.

`models_declare` takes the declaration as JSON data (decision 4 of the catalog: the JSON is
canonical, the generated class is its compiled form, and `sldb.api.create_model` does that
compiling); with `kind: "property"` the same primitive declares a relation type, so the store has
one vocabulary for what may be linked. `anchors_attach` records the anchor block of a ref or a
selection and writes its `CodeAnchorDoc`; `anchors_resolve` answers states as data, never as errors.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any
import sldb.api as api
import sldb.api.anchors as anchors_api

from .changes import apply_changes
from .envelope import conflict, doc_ref, export_id, missing, rejected, require, slash, usage

ANCHOR_STATES = {"intact": "intact", "changed": "moved", "reconnected": "moved"}


def _finding(finding: Any) -> dict[str, Any]:
    raw = finding.as_dict() if hasattr(finding, "as_dict") else dict(finding)
    return {"code": raw.get("code", ""), "severity": raw.get("level", "error"), "subject": raw.get("subject", ""),
            "message": raw.get("what") or raw.get("message", ""), "expected": raw.get("fix")}


def models_declare(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Declare a model (JSON data compiled to its class) or, with `kind: property`, a relation type."""
    name = request.get("class") or request.get("name")
    if not name:
        raise usage("`models_declare` needs `class` (or `name`)")
    if request.get("kind") == "property":
        payload = {"title": request.get("title") or name, "name": name, "source_types": request.get("source_types") or request.get("sources") or [],
                   "target_types": request.get("target_types") or request.get("targets") or [], "cardinality": request.get("cardinality") or "many_to_many",
                   "description": request.get("description", "")}
        result = apply_changes(ctx, [{"id": str(name), "action": "create", "model": "RelationTypeDoc", "payload": payload}])
        if result["rejections"]:
            raise rejected("declaring the relation type was rejected", {"rejections": result["rejections"]})
        return {"class": name, "kind": "property", "draft": False}
    fields = request.get("fields") or []
    if not fields:
        raise rejected("a model declaration needs at least one field", {"class": name})
    declaration = {"name": name, "fields": fields, **{k: request[k] for k in ("template", "base", "containment", "references", "compositions", "semantics", "authority", "family") if request.get(k) is not None}}
    created = api.create_model(ctx.store_path, declaration, pythonpath=str(ctx.project_root))
    return {"class": name, "kind": "class", "draft": False, "model_ref": created.model_ref if hasattr(created, "model_ref") else None}


def models_read(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """One description of a model: its shape, fields and template anchors."""
    name = request.get("class") or request.get("name") or request.get("model")
    if not name:
        raise usage("`models_read` needs `class`")
    if not api.is_model_registered(ctx.store_path, str(name)):
        raise missing(f"the store registers no model named {name!r}", {"class": name})
    description = api.describe_model(ctx.store_path, str(name), pythonpath=str(ctx.project_root)).model_dump(mode="json")
    fields = description.pop("fields", [])
    documents = description.pop("documents", [])
    model_type = api.load_registered_model(ctx.store_path, str(name), pythonpath=str(ctx.project_root)).model_type
    return {"class": name, "shape": description, "fields": fields, "template_anchors": api.template_anchors(model_type), "documents": documents}


def models_remove(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Retire a model's declaration; live documents need an explicit `untrack_documents` first."""
    name = request.get("class") or request.get("name") or request.get("model")
    if not name:
        raise usage("`models_remove` needs `class`")
    if request.get("confirm") is not True:
        raise conflict("removing a model needs `confirm: true`; nothing was removed", {"class": name})
    live = api.select_documents(ctx.store_path, {"model": str(name)})
    untrack = bool(request.get("untrack_documents"))
    if live and not untrack:
        raise conflict(f"{len(live)} document(s) of {name} are live; say what happens to them (`untrack_documents: true`)", {"class": name, "documents": len(live)})
    api.remove_model(ctx.store_path, str(name), untrack_documents=untrack)
    return {"class": name, "retired": True, "untracked": len(live) if untrack else 0}


def _store_findings(ctx: Any) -> list[dict[str, Any]]:
    report = api.check_store(ctx.store_path, ctx.project_root)
    out = [{"code": "store/error", "severity": "error", "subject": "store", "message": str(e)} for e in report.get("errors", [])]
    out += [{"code": "store/alert", "severity": "alert", "subject": "store", "message": str(a)} for a in report.get("alerts", [])]
    return out


def validate(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Findings with their explanation, by scope: doc, model, edges, store or roundtrip."""
    scope_name = request.get("scope") or "store"
    target = request.get("target")
    if scope_name == "edges":
        report = api.check_edges(ctx.store_path)
        findings = [{"code": "edges/invalid", "severity": "error", "subject": str(target or "store"), "message": str(e)} for e in report.errors]
    elif scope_name == "store":
        findings = _store_findings(ctx)
    elif scope_name == "doc":
        doc = target or (export_id(doc_ref(request)) if request.get("doc") else None)
        findings = [_finding(f) for f in api.rules_check(ctx.store_path, subject=doc)]
    elif scope_name == "model":
        if not target:
            raise usage("`validate` with scope `model` needs `target`")
        if not api.is_model_registered(ctx.store_path, str(target)):
            raise missing(f"the store registers no model named {target!r}", {"model": target})
        try:
            api.describe_model(ctx.store_path, str(target), pythonpath=str(ctx.project_root))
        except Exception as error:
            findings = [{"code": "model/invalid", "severity": "error", "subject": str(target), "message": str(error)}]
        else:
            findings = [_finding(f) for f in api.rules_check(ctx.store_path) if str(getattr(f, "subject", "")).startswith(f"{target}:")] 
    elif scope_name == "roundtrip":
        doc = doc_ref(request) if request.get("doc") else None
        if doc is None:
            raise usage("`validate` with scope `roundtrip` needs `doc`")
        payload = dict(api.runtime_document(ctx.store_path, None, slash(doc)).payload)
        report_rt = api.render_model_with_roundtrip(doc[0], payload, store_path=ctx.store_path, pythonpath=str(ctx.project_root))
        findings = [] if report_rt["ok"] else [{"code": "roundtrip/differs", "severity": "error", "subject": export_id(doc), "message": "rendering does not extract back unchanged", "expected": report_rt["differences"]}]
    else:
        raise usage(f"`scope` is doc|model|edges|store|roundtrip, not {scope_name!r}", {"scope": scope_name})
    return {"findings": findings, "scope": scope_name, "target": target}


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
    return {"taken": bool(data.get("taken")), "effects": data.get("effects"), "findings": [_finding(f) if hasattr(f, "as_dict") else f for f in (data.get("findings") or [])], "document": data.get("document"), "source": data.get("source"), "target": data.get("target"), "alerts": data.get("alerts") or []}


def _anchor_block(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    selector = request.get("selector") or {}
    ref = selector.get("ref") or request.get("ref")
    source = request.get("source") or selector.get("source")
    if isinstance(selector.get("selection"), dict) and source:
        return anchors_api.record_anchor_from_selection(ctx.project_root, str(source), selector["selection"])
    if ref:
        return anchors_api.record_anchor(ctx.project_root, str(ref))
    if source and selector:
        text_ref = f"{source}#{selector.get('section', '')}" if selector.get("section") is not None else None
        if text_ref:
            return anchors_api.record_anchor(ctx.project_root, text_ref)
    raise usage("`anchors_attach` needs `selector.ref`, or `source` with `selector.selection`/`selector.section`")


def anchors_attach(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Record an anchor block for a ref or selection and write its `CodeAnchorDoc`."""
    block = _anchor_block(ctx, request)
    doc = export_id(doc_ref(request)) if (request.get("doc") or request.get("model")) else None
    name = request.get("name") or re.sub(r"[^A-Za-z0-9_.-]+", "-", str(block.get("ref", "anchor"))).strip("-")
    claim = request.get("claim") or (f"Anchored from {doc}" if doc else "Anchor recorded by sldb primitives.")
    target = Path(request["path"]) if request.get("path") else ctx.project_root / "anchors" / f"{name}.md"
    written = anchors_api.write_anchor(ctx.store_path, str(ctx.project_root), target, block, claim, name, actor=ctx.actor)
    return {"anchor": getattr(written, "name", name), "fingerprint": block.get("seen"), "ref": block.get("ref"), "path": str(getattr(written, "path", target))}


def anchors_resolve(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Resolve anchors by id or by document; a loose anchor is a state in the data, not an error."""
    if request.get("anchors"):
        reports = {r.document: r for r in anchors_api.check_anchors(ctx.store_path, str(ctx.project_root))}
        rows = []
        for anchor in request["anchors"]:
            name = str(anchor).split(":")[-1]
            report = reports.get(name)
            if report is None:
                raise missing(f"no anchor document named {name!r}", {"anchor": anchor})
            state = report.state.value if hasattr(report.state, "value") else str(report.state)
            rows.append({"id": name, "state": ANCHOR_STATES.get(state, "loose"), "raw_state": state, "ref": report.ref, "fingerprint_now": report.what()})
        return {"anchors": rows}
    doc = request.get("doc") or request.get("document")
    if doc:
        result = api.anchors_resolve(ctx.store_path, document=str(doc))
        return {"anchors": result, "doc": doc}
    if request.get("target"):
        return {"anchors": api.anchors_resolve(ctx.store_path, target=str(request["target"]))}
    raise usage("`anchors_resolve` needs `anchors`, `doc` or `target`")
