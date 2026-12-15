"""``POST /anchors``, ``GET /anchors`` and ``GET /anchors/coverage`` of `sldb serve`.

Write: body ``{ref, claim, path, name?}`` records the symbol ``ref`` names and writes
its ``CodeAnchorDoc`` at ``path`` (under ``project_root``) through ``sldb.api.anchors``;
or ``{source, selection, claim, path, name?}`` anchors on the node the selection
resolves to, keeping its exact quote; answers ``{ok, name, path, ref, state}``
(plus ``selection``/``quote``/``annotation`` in selection mode). Bad body, unknown
symbol or a path outside the root: 400, nothing written. List: every anchor with its ``check_anchors`` state
and source file. Coverage: anchors grouped by source file, counted by state
(``anchor_coverage``). The one-anchor fragment route stays in ``anchor_routes``.
"""
from __future__ import annotations
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any
from sldb.api.anchors import anchor_coverage, check_anchors, record_anchor, record_anchor_from_selection, write_anchor
from sldb.api.anchors.anchor_docs import ref_root
from sldb.cli.serve.responses import read_json_body
from sldb.cli.serve.save_routes import SAVE_LOCK
from sldb.models.code_ref import parse_code_ref

JsonDict = dict[str, Any]


def dispatch_anchor_write(handler: BaseHTTPRequestHandler, store_path: Path, project_root: Path, pythonpath: str) -> tuple[JsonDict, int]:
    request, error = _write_request(handler)
    if error is not None:
        return error
    target, error = _write_target(request, project_root)
    if error is not None:
        return error
    block, error = _recorded(store_path, project_root, request)
    if error is not None:
        return error
    return _written(store_path, pythonpath, project_root, target, block, request), 200


def _write_request(handler):
    try:
        request = read_json_body(handler)
    except ValueError:
        return {}, ({"ok": False, "error": "Invalid body: expected a JSON object."}, 400)
    if not _write_fields(request):
        return {}, ({"ok": False, "error": "Invalid body: expected {ref, claim, path} or {source, selection, claim, path}, and optional name."}, 400)
    return request, None


def _write_fields(request: JsonDict) -> bool:
    common = all(isinstance(request.get(key), str) and request[key] for key in ("claim", "path"))
    by_ref = isinstance(request.get("ref"), str) and bool(request["ref"])
    by_selection = isinstance(_source(request), str) and isinstance(request.get("selection"), dict)
    return common and (by_ref or by_selection) and (request.get("name") is None or isinstance(request.get("name"), str))


def _source(request: JsonDict) -> Any:
    return request.get("source") or request.get("source_path")


def _write_target(request, project_root):
    raw = Path(request["path"])
    target = raw if raw.is_absolute() else project_root / raw
    if not target.resolve().is_relative_to(project_root.resolve()):
        return None, ({"ok": False, "error": f"Anchor path outside project root: {request['path']}"}, 400)
    return target, None


def _recorded(store_path, project_root, request):
    try:
        if isinstance(request.get("selection"), dict) and _source(request):
            return record_anchor_from_selection(project_root, _source(request), request["selection"]), None
        return record_anchor(ref_root(store_path, str(request.get("ref", ""))), request["ref"]), None  # `code:` refs resolve under the declared code_root
    except (ValueError, FileNotFoundError) as exc:
        return None, ({"ok": False, "error": str(exc)}, 400)


def _written(store_path, pythonpath, project_root, target, block, request):
    with SAVE_LOCK:
        written = write_anchor(store_path, pythonpath, target, block, request["claim"], request.get("name"))
    state = next((r.state.value for r in check_anchors(store_path, pythonpath) if r.document == written.name), "lost")
    answer = {"ok": True, "name": written.name, "path": _rel(written.path, project_root), "ref": block["ref"], "state": state}
    return {**answer, **_selection_answer(block)}


def _selection_answer(block: JsonDict) -> JsonDict:
    if "selection" not in block:
        return {}
    return {"selection": block["selection"], "quote": block["selection"]["quote"], "annotation": block.get("annotation")}


def _rel(path, project_root):
    return Path(path).resolve().relative_to(project_root.resolve()).as_posix() if Path(path).resolve().is_relative_to(project_root.resolve()) else str(path)


def dispatch_anchors(route: str, store_path: Path, pythonpath: str) -> tuple[JsonDict, int]:
    """`GET /anchors` (every anchor and its state) and `GET /anchors/coverage` (by source)."""
    if route == "/anchors/coverage":
        sources = anchor_coverage(store_path, pythonpath)
        return {"sources": sources, "total": sum(s["total"] for s in sources)}, 200
    return {"anchors": [_listed(r) for r in check_anchors(store_path, pythonpath)]}, 200


def _listed(report) -> JsonDict:
    parsed = parse_code_ref(report.ref)
    return {**report.as_dict(), "source": parsed[0] if parsed is not None else report.ref}
