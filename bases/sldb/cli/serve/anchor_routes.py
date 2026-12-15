"""GET /anchors/<name>: one ``CodeAnchorDoc``'s fragment lines and its state.

Read-only: ``{path, start_line, end_line, lines, state}``; each line is
``{n, text, in_fragment}`` with ``context`` lines (default 3) around the
fragment. State comes from ``check_anchors``; lines are read under
``project_root``. Missing file: ``lost``, no lines. Unknown anchor: 404.
Malformed ref or path outside ``project_root``: 400, nothing read.
"""
from __future__ import annotations
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any
from urllib.parse import unquote
from sldb.api.anchors import check_anchors
from sldb.api.anchors.anchor_docs import anchor_documents
from sldb.api.anchors.record_anchor import symbol_of
from sldb.cli.serve.params import query_params
from sldb.models.code_ref import parse_code_ref

JsonDict = dict[str, Any]


def dispatch_anchor(handler: BaseHTTPRequestHandler, route: str, store_path: Path, project_root: Path, pythonpath: str) -> tuple[JsonDict, int]:
    name = unquote(route.removeprefix("/anchors/"))
    if not name or "/" in name:
        return {"ok": False, "error": f"Unknown route: {route}"}, 404
    context, error = _context(query_params(handler))
    if error is not None:
        return error, 400
    doc = next((d for d in anchor_documents(store_path, pythonpath) if d.name == name), None)
    if doc is None:
        return {"ok": False, "error": f"Unknown anchor: {name}"}, 404
    return _respond(doc, name, context, store_path, project_root, pythonpath)


def _respond(doc, name, context, store_path, project_root, pythonpath):
    target, error = _target(doc, project_root)
    if error is not None:
        return error, 400
    path, qualified, full = target
    if not full.is_file():
        return _empty(path, "lost"), 200
    return _fragment(path, qualified, full, project_root, context, _state(store_path, pythonpath, name)), 200


def _target(doc, project_root):
    ref = str(doc.payload.get("ref", ""))
    parsed = parse_code_ref(ref)
    if parsed is None:
        return None, {"ok": False, "error": f"Invalid anchor reference: {ref}"}
    path, qualified = parsed
    full = (project_root / path).resolve()
    if not full.is_relative_to(project_root.resolve()):
        return None, {"ok": False, "error": f"Anchor path outside project root: {path}"}
    return (path, qualified, full), None


def _fragment(path, qualified, full, project_root, context, state):
    span = _span(project_root, path, qualified)
    if span is None:
        return _empty(path, state)
    start, end = span
    return {"path": path, "start_line": start, "end_line": end, "lines": _lines(full, start, end, context), "state": state}


def _lines(full, start, end, context):
    file_lines = full.read_text(encoding="utf-8", errors="replace").splitlines()
    return [{"n": n, "text": file_lines[n - 1], "in_fragment": start <= n <= end} for n in range(max(1, start - context), min(len(file_lines), end + context) + 1)]


def _empty(path, state):
    return {"path": path, "start_line": None, "end_line": None, "lines": [], "state": state}


def _state(store_path, pythonpath, name):
    report = next((r for r in check_anchors(store_path, pythonpath) if r.document == name), None)
    return report.state.value if report is not None else "lost"


def _span(project_root, path, qualified):
    try:
        found = symbol_of(project_root, path, qualified)
    except Exception:
        return None
    span = (found or {}).get("span") or {}
    if "start_line" not in span or "end_line" not in span:
        return None
    return int(span["start_line"]), int(span["end_line"])


def _context(params):
    raw = params.get("context", "3")
    try:
        value = int(raw)
    except ValueError:
        return 3, {"ok": False, "error": "Invalid parameter context: expected an integer"}
    if value < 0:
        return 3, {"ok": False, "error": "Invalid parameter context: expected a non-negative integer"}
    return value, None
