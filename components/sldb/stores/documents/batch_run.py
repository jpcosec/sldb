"""Running one batch inside an open transaction (`apply_batch`, `undo_batches`): its changes are
prevalidated and ordered, refused as a whole when an edge they write is invalid, then applied, and
what they replaced is kept to undo them."""

from __future__ import annotations

from typing import Any, Callable

from sldb.stores.documents.batch_edges import EdgeRejection, batch_edge_violations
from sldb.stores.documents.batch_inverse import before, documents, inverse
from sldb.stores.documents.batch_prevalidate import prevalidate_changes
from sldb.stores.documents.batch_report import BatchReport
from sldb.stores.documents.provenance_stamp import pinned_provenance
from sldb.stores.documents.transaction import Transaction

_ORDER = {"create": 0, "track": 0, "update": 1, "move": 2, "untrack": 3, "delete": 3}


_APPLY: dict[str, Callable[[Transaction, dict[str, Any]], Any]] = {
    "create": lambda tx, c: tx.create(c["model"], c["id"], c["payload"], c.get("path")),
    "track": lambda tx, c: tx.track(c["path"], c["model"], c["id"]),
    "update": lambda tx, c: tx.update(c["id"], c["payload"], c.get("expected_source_hash"), c.get("expected")),
    "move": lambda tx, c: tx.move(c["id"], c["path"]),
    "untrack": lambda tx, c: tx.untrack(c["id"]),
    "delete": lambda tx, c: tx.delete(c["id"]),
}


def _change_alerts(change: dict[str, Any], ref: Any) -> list[dict[str, Any]]:
    """The alerts a written change raised: only a create, update or track carries them."""
    return list(getattr(ref, "alerts", []) or []) if change["action"] in ("create", "update", "track") else []


def run_batch(location: Any, tx: Transaction, changes: list[dict[str, Any]], pythonpath: str | None, pins: dict[str, dict[str, Any]] | None = None) -> BatchReport:
    plan = plan_changes(location, changes, pythonpath)
    rejections = batch_edge_violations(location, plan)  # under the same lock and transaction as the writes below
    if rejections:
        raise EdgeRejection(rejections)
    prior = before(location, plan, pythonpath)  # what each change replaces, read under the lock
    alerts = [alert for change in plan for alert in _change_alerts(change, _applied(tx, change, (pins or {}).get(change["id"])))]
    saved = [change["id"] for change in plan]
    undo = inverse(location, prior)
    return BatchReport(saved=saved, inverse=undo, documents=documents(prior, undo), alerts=alerts)


def plan_changes(location: Any, changes: list[dict[str, Any]], pythonpath: str | None) -> list[dict[str, Any]]:
    return sorted(prevalidate_changes(location, changes, pythonpath), key=lambda change: _ORDER[change["action"]])


def _applied(tx: Transaction, change: dict[str, Any], pin: dict[str, Any] | None = None) -> Any:
    with pinned_provenance(pin):
        return _APPLY[change["action"]](tx, change)
