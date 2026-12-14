"""Anchor primitives: `anchors_attach` records a block, `anchors_resolve` answers states as data."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any
import sldb.api as api
import sldb.api.anchors as anchors_api
from sldb.api.anchors.anchor_docs import ref_root

from .envelope import doc_ref, export_id, missing, usage

ANCHOR_STATES = {"intact": "intact", "changed": "moved", "reconnected": "moved"}


def _anchor_block(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    selector = request.get("selector") or {}
    ref, source = selector.get("ref") or request.get("ref"), request.get("source") or selector.get("source")
    if isinstance(selector.get("selection"), dict) and source:
        return anchors_api.record_anchor_from_selection(ctx.project_root, str(source), selector["selection"])
    if ref:
        return anchors_api.record_anchor(ref_root(ctx.store_path, str(ref)), str(ref))  # `code:` refs resolve under the declared code_root
    if source and selector.get("section") is not None:
        return anchors_api.record_anchor(ctx.project_root, f"{source}#{selector.get('section', '')}")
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


def _anchor_row(anchor: Any, reports: dict[str, Any]) -> dict[str, Any]:
    name = str(anchor).split(":")[-1]
    report = reports.get(name)
    if report is None:
        raise missing(f"no anchor document named {name!r}", {"anchor": anchor})
    state = report.state.value if hasattr(report.state, "value") else str(report.state)
    return {"id": name, "state": ANCHOR_STATES.get(state, "loose"), "raw_state": state, "ref": report.ref, "fingerprint_now": report.what()}


def _listed_rows(ctx: Any, request: dict[str, Any]) -> list[dict[str, Any]]:
    reports = {r.document: r for r in anchors_api.check_anchors(ctx.store_path, str(ctx.project_root))}
    return [_anchor_row(anchor, reports) for anchor in request["anchors"]]


def anchors_resolve(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Resolve anchors by id or by document; a loose anchor is a state in the data, not an error."""
    if request.get("anchors"):
        return {"anchors": _listed_rows(ctx, request)}
    doc = request.get("doc") or request.get("document")
    if doc:
        return {"anchors": api.anchors_resolve(ctx.store_path, document=str(doc)), "doc": doc}
    if request.get("target"):
        return {"anchors": api.anchors_resolve(ctx.store_path, target=str(request["target"]))}
    raise usage("`anchors_resolve` needs `anchors`, `doc` or `target`")
