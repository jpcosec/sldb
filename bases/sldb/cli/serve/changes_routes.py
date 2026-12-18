"""POST /changes/{propose,apply,undo}: the MCP change operations over HTTP, with a common verdict.

Every answer is `{status: accepted|rejected|conflict, reason, version}` (plus the
operation's own detail); `version` is the store fingerprint as it stands after
the operation, and the one a client passes back as `expected_store_hash` when
applying. Nothing here reimplements the operations: they are
`sldb.api.changes_ops`, the same functions the MCP primitives call.
"""

from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

from sldb.api.change_translation import ChangeUsageError
from sldb.api.changes_ops import UnknownPlanError, apply_changes, propose_changes, undo_changes
from sldb.stores.documents.nothing_to_undo import NothingToUndo
from sldb.stores.store_fingerprint import store_fingerprint
from sldb.cli.serve.responses import read_json_body
from sldb.core.exceptions import ConflictError

CHANGE_ROUTES = ("/changes/propose", "/changes/apply", "/changes/undo")
CHANGE_DOCS = {"/changes/propose": "Propose a batch of changes; answers the plan and its verdict without writing.",
               "/changes/apply": "Apply a proposed plan when the store is still at its version.",
               "/changes/undo": "Undo the last applied batch."}
_LOCK = threading.Lock()


def _version(store_path: Path) -> str | None:
    try:
        return store_fingerprint(store_path).store_hash
    except Exception:
        return None


def _verdict(store_path: Path, status: str, reason: str, **detail: Any) -> dict[str, Any]:
    return {"ok": status == "accepted", "status": status, "reason": reason, "version": _version(store_path), **detail}


def _plans(handler: BaseHTTPRequestHandler) -> dict[str, Any]:
    plans = getattr(handler, "change_plans", None)
    if plans is None:
        plans = {}
        type(handler).change_plans = plans
    return plans


def _refusal(store_path: Path, error: Exception) -> tuple[dict[str, Any], int]:
    """A store refusal as verdict: conflict when a guard moved, rejected otherwise, usage 400."""
    if isinstance(error, ConflictError):
        return _verdict(store_path, "conflict", str(error)), 409
    if isinstance(error, (ChangeUsageError, UnknownPlanError)):
        return _verdict(store_path, "rejected", str(error)), 400
    if isinstance(error, NothingToUndo):
        return _verdict(store_path, "rejected", str(error), remaining=error.remaining), 422
    return _sldb_refusal(store_path, error)


def _sldb_refusal(store_path: Path, error: Exception) -> tuple[dict[str, Any], int]:
    rejections = getattr(error, "rejections", None)
    if rejections:
        return _verdict(store_path, "rejected", str(error), rejections=rejections), 422
    if type(error).__module__.startswith("sldb.") or isinstance(error, ValueError):
        return _verdict(store_path, "rejected", str(error)), 422
    raise error


def _propose(body: dict[str, Any], store_path: Path, plans: dict[str, Any]) -> tuple[dict[str, Any], int]:
    try:
        result = propose_changes(store_path, body.get("changes"), plans, body.get("checks"))
    except Exception as error:
        return _refusal(store_path, error)
    if result["rejections"]:
        reason = "; ".join(str(r.get("message") or r) for r in result["rejections"])
        return _verdict(store_path, "rejected", reason, plan=result["plan"], batch=result["batch"], rejections=result["rejections"]), 422
    return _verdict(store_path, "accepted", "planned; nothing written", plan=result["plan"], batch=result["batch"], rejections=[]), 200


def _apply(body: dict[str, Any], store_path: Path, plans: dict[str, Any]) -> tuple[dict[str, Any], int]:
    plan = body.get("plan") or body.get("batch") or body.get("changes")
    try:
        result = apply_changes(store_path, plan, plans, body.get("expected_store_hash") or body.get("version"))
    except Exception as error:
        return _refusal(store_path, error)
    return _verdict(store_path, "accepted", "applied", applied=result["applied"], batch=result["batch"], alerts=result["alerts"]), 200


def _undo(body: dict[str, Any], store_path: Path) -> tuple[dict[str, Any], int]:
    try:
        result = undo_changes(store_path, int(body.get("steps") or 1), body.get("batch") or body.get("batch_id"))
    except Exception as error:
        return _refusal(store_path, error)
    return _verdict(store_path, "accepted", "undone", undone=result["undone"], applied=result["applied"], remaining=result["remaining"]), 200


def dispatch_changes(handler: BaseHTTPRequestHandler, route: str, store_path: Path) -> tuple[dict[str, Any], int]:
    """One change operation under the lock the other writers (`/save`) serialize with."""
    body = read_json_body(handler)
    with _LOCK:
        if route == "/changes/propose":
            return _propose(body, store_path, _plans(handler))
        if route == "/changes/apply":
            return _apply(body, store_path, _plans(handler))
        return _undo(body, store_path)
