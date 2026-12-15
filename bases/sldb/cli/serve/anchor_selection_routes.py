"""Resolve a selection over ``sldb serve``: ``POST``/``GET /anchors/resolve-selection``.

POST body ``{path, selection}`` (``path`` or ``source`` names the source file) or a
bare selection with ``path``; GET takes the same fields as query parameters
(``path``, ``start_offset``/``end_offset`` or the line/column fields, integers).
Both answer the ``resolve_selection`` result; an invalid selection or a path
outside the root is 400 and reads nothing else.
"""
from __future__ import annotations
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any
from sldb.api.anchors import resolve_selection
from sldb.cli.serve.params import query_params
from sldb.cli.serve.responses import read_json_body

_FIELDS = ("start_offset", "end_offset", "start_line", "end_line", "start_column", "end_column")


def dispatch_anchor_resolve(handler: BaseHTTPRequestHandler, project_root: Path) -> tuple[dict[str, Any], int]:
    try:
        body = read_json_body(handler)
    except ValueError:
        return {"ok": False, "error": "Invalid body: expected a JSON object."}, 400
    return _resolve(project_root, _source(body), body.get("selection") if isinstance(body.get("selection"), dict) else body)


def dispatch_anchor_resolve_query(handler: BaseHTTPRequestHandler, project_root: Path) -> tuple[dict[str, Any], int]:
    params = query_params(handler)
    selection, error = _selection_params(params)
    if error is not None:
        return error, 400
    return _resolve(project_root, params.get("path") or params.get("source"), selection)


def _source(body: dict[str, Any]) -> Any:
    return body.get("path") or body.get("source") or body.get("source_path")


def _resolve(project_root: Path, path: Any, selection: Any) -> tuple[dict[str, Any], int]:
    if not isinstance(path, str) or not path or not isinstance(selection, dict):
        return {"ok": False, "error": "Expected {path, selection} with a selection range."}, 400
    try:
        return {"ok": True, **resolve_selection(project_root, path, selection)}, 200
    except (ValueError, FileNotFoundError) as exc:
        return {"ok": False, "error": str(exc)}, 400


def _selection_params(params: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any] | None]:
    selection = {}
    for field in _FIELDS:
        if field not in params:
            continue
        try:
            selection[field] = int(params[field])
        except (TypeError, ValueError):
            return {}, {"ok": False, "error": f"Invalid parameter {field}: expected an integer"}
    return selection, None
