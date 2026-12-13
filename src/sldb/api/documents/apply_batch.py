"""Several document changes applied as one: prevalidated together, then written in one
transaction, so a batch applies whole or not at all. `plan_batch` is the same prevalidation
without writing.

A change is a dict: `id` (the document name, unique in the batch), `action` (`create`,
`update`, `move`, `delete`, `track`, `untrack`), and by action `model` (create, track),
`payload` (create, update), `path` (move, track; optional for create, else the model's
default directory). Any action over a tracked document takes the guards
`expected_source_hash`, `expected_content_hash` (the text without its provenance block) and
`expected` (the full current payload). Creates and tracks go first, then updates, moves, and
last untracks and deletes (request order within each group).

The store lock is held (waiting for it) from prevalidation to the last write, so a concurrent
process cannot change a guarded document in between. Nothing is written when prevalidation
raises; a failure while applying rolls the whole batch back and re-raises."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from sldb.api.documents.batch_edges import EdgeRejection, batch_edge_violations
from sldb.api.documents.batch_inverse import before, documents, inverse
from sldb.api.documents.batch_prevalidate import prevalidate_changes
from sldb.api.documents.batch_report import BatchReport
from sldb.api.documents.provenance_stamp import pinned_provenance
from sldb.api.documents.transaction import Transaction, transaction
from sldb.api.stores.open_store import open_store
from sldb.api.stores.store_fingerprint import require_store_hash
from sldb.api.actor import current_actor
from sldb.store import write_journal
from sldb.store.io import store_lock

_ORDER = {"create": 0, "track": 0, "update": 1, "move": 2, "untrack": 3, "delete": 3}
_APPLY: dict[str, Callable[[Transaction, dict[str, Any]], Any]] = {
    "create": lambda tx, c: tx.create(c["model"], c["id"], c["payload"], c.get("path")),
    "track": lambda tx, c: tx.track(c["path"], c["model"], c["id"]),
    "update": lambda tx, c: tx.update(c["id"], c["payload"], c.get("expected_source_hash"), c.get("expected")),
    "move": lambda tx, c: tx.move(c["id"], c["path"]),
    "untrack": lambda tx, c: tx.untrack(c["id"]),
    "delete": lambda tx, c: tx.delete(c["id"]),
}


def plan_batch(store: str | Path | None, changes: list[dict[str, Any]], pythonpath: str | None = None, expected_store_hash: str | None = None) -> BatchReport:
    """Prevalidate `changes` under the lock as `apply_batch` would, and write nothing.

    Shape, model, payload round-trip, guards and targets are checked, and the edges the batch
    creates or changes are checked against their relation types (classes, cardinality,
    condition) on a copy of the edge index with the batch applied. The `on_write` rules are not
    evaluated.

    Returns:
        A report with `applied=False`, `planned` the ids in the order `apply_batch` would write
        them, and `rejections` the edge violations the batch would introduce (empty when valid).

    Raises:
        What `apply_batch` raises during prevalidation.
    """
    location = open_store(store)
    with store_lock(location.store_path, wait=True):
        require_store_hash(location.store_path, expected_store_hash)
        plan = _plan(location, changes, pythonpath)
        return BatchReport(saved=[], applied=False, planned=[c["id"] for c in plan], rejections=batch_edge_violations(location, plan))


def apply_batch(store: str | Path | None, changes: list[dict[str, Any]], pythonpath: str | None = None, expected_store_hash: str | None = None, via: str | None = None, authority: str | None = None) -> BatchReport:
    """Prevalidate `changes` and apply them in one transaction (see the module for a change).

    `via` and `authority` stamp the provenance of every document written (the defaults
    stay `create_document`/`save_document_payload` and the model's authority).

    Returns:
        The ids applied, in order, `alerts` with the `on_write` alerts of each document
        written, and `inverse`: the batch that undoes this one, guarded by the
        content hashes this one left (`apply_batch(store, report.inverse)` puts it back).

    Raises:
        EdgeRejection: The edges the batch creates or changes violate their relation type
            (classes, cardinality, condition); `rejections` carries each violation as data and
            nothing was written, checked inside the same lock and transaction as the writes.
        SLDBValidationError: A malformed change, or a payload the model rejects (G4).
        ConflictError: A guard that does not match the document's current state, or
            `expected_store_hash` (a `StoreFingerprint.store_hash` read earlier) no
            longer matches the store root: checked under the store lock, before
            anything is written, so the rejection is atomic.
        SLDBStoreError: A document or file that exists where it must not, or is missing.
        RollbackError: A failure while applying whose rollback could not restore every file.
    """
    location = open_store(store)
    with store_lock(location.store_path, wait=True):  # guards are checked and writes made under one lock
        require_store_hash(location.store_path, expected_store_hash)
        with transaction(location.store_path, pythonpath, via=via, authority=authority) as tx:
            report = _run(location, tx, changes, pythonpath)
        return _journaled(location, report)


def apply_batches(store: str | Path | None, batches: list[list[dict[str, Any]]], pythonpath: str | None = None, expected_store_hash: str | None = None, via: str | None = None, authority: str | None = None) -> list[BatchReport]:
    """Apply `batches` one after the other in one transaction under one lock: each batch is
    prevalidated against the state the previous one left, and if any raises, nothing of any
    of them stays written (the exception is `apply_batch`'s). One report per batch, in order.
    This is what lets a chain of inverses touching the same document be checked step by step."""
    location = open_store(store)
    with store_lock(location.store_path, wait=True):
        require_store_hash(location.store_path, expected_store_hash)
        with transaction(location.store_path, pythonpath, via=via, authority=authority) as tx:
            reports = [_run(location, tx, changes, pythonpath) for changes in batches]
        return [_journaled(location, report) for report in reports]


def _journaled(location: Any, report: BatchReport) -> BatchReport:
    """Record the applied batch in the store's write journal (under the lock, after the commit)."""
    entry = write_journal.record(location.store_path, current_actor(), report.documents, report.inverse)
    return report.model_copy(update={"batch_id": entry["batch_id"]})


def _run(location: Any, tx: Transaction, changes: list[dict[str, Any]], pythonpath: str | None, pins: dict[str, dict[str, Any]] | None = None) -> BatchReport:
    plan = _plan(location, changes, pythonpath)
    rejections = batch_edge_violations(location, plan)  # under the same lock and transaction as the writes below
    if rejections:
        raise EdgeRejection(rejections)
    prior = before(location, plan, pythonpath)  # what each change replaces, read under the lock
    saved: list[str] = []
    alerts: list[dict[str, Any]] = []
    for change in plan:
        ref = _applied(tx, change, (pins or {}).get(change["id"]))
        saved.append(change["id"])
        if change["action"] in ("create", "update", "track"):
            alerts.extend(getattr(ref, "alerts", []) or [])
    undo = inverse(location, prior)
    return BatchReport(saved=saved, inverse=undo, documents=documents(prior, undo), alerts=alerts)


def _plan(location: Any, changes: list[dict[str, Any]], pythonpath: str | None) -> list[dict[str, Any]]:
    return sorted(prevalidate_changes(location, changes, pythonpath), key=lambda change: _ORDER[change["action"]])


def _applied(tx: Transaction, change: dict[str, Any], pin: dict[str, Any] | None = None) -> Any:
    with pinned_provenance(pin):
        return _APPLY[change["action"]](tx, change)
