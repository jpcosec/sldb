"""Propose, apply and undo changes over one store: the one implementation behind transports.

A change is one JSON object in the form `sldb.api.apply_batch` takes, or a typed
form the classic MCP write tools take; `change_translation.translate` turns every
requested change into the batch form. Proposing plans with `sldb.api.plan_batch`
and writes nothing; the plan answered is the list applying takes back, and when
the caller keeps a `plans` dict the server also remembers it by the batch id
`plan_batch` reports, for that dict's lifetime (one server process).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.change_translation import ChangeUsageError, translate
from sldb.stores.documents.apply_batch import apply_batch, plan_batch
from sldb.stores.documents.undo_batches import undo_batches

__all__ = ["UnknownPlanError", "apply_batch_changes", "apply_changes", "propose_changes", "undo_changes"]


class UnknownPlanError(LookupError):
    """A batch id no proposal in this process produced (or kept)."""


def apply_batch_changes(store_path: Path, changes: list[dict[str, Any]], expected_store_hash: str | None = None) -> dict[str, Any]:
    """`apply_batch` on batch-form changes: whole, or nothing and the cause (as an exception)."""
    report = apply_batch(store_path, changes, expected_store_hash=expected_store_hash)
    alerts = [a.as_dict() if hasattr(a, "as_dict") else a for a in report.alerts]
    return {"applied": list(report.saved), "batch": report.batch_id, "alerts": alerts, "rejections": report.rejections}


def propose_changes(store_path: Path, changes: Any, plans: dict[str, Any] | None = None, checks: Any = None) -> dict[str, Any]:
    """Plan the changes without writing (`plan_batch`); rejections come as data."""
    plan = translate(store_path, changes)
    report = plan_batch(store_path, plan)
    batch_id = str(report.batch_id) if report.batch_id else f"plan-{len(plans) + 1 if plans is not None else 1}"
    if plans is not None:
        plans[batch_id] = plan
    return {"plan": plan, "rejections": report.rejections, "batch": batch_id, "checks": checks or []}


def resolve_plan(plan: Any, plans: dict[str, Any] | None) -> Any:
    """The changes to apply: a batch id resolves through `plans`; a list is itself."""
    if isinstance(plan, str):
        if plans is None or plan not in plans:
            raise UnknownPlanError(f"no plan with batch id {plan!r} was proposed in this server process")
        return plans[plan]
    if not plan:
        raise ChangeUsageError("`changes_apply` needs `plan` (a list of changes, or the batch id of a proposal)")
    return plan


def needs_translation(plan: Any) -> bool:
    """Whether a returned plan is in a typed form and must be translated again."""
    return isinstance(plan, list) and any(isinstance(c, dict) and (c.get("r") or c.get("action") in ("assert_edge", "retract_edge") or (c.get("name") and "fields" in c)) for c in plan)


def apply_changes(store_path: Path, plan: Any, plans: dict[str, Any] | None = None, expected_store_hash: str | None = None) -> dict[str, Any]:
    """Apply a plan (the list `propose_changes` answered, or its batch id) whole, or nothing."""
    changes = resolve_plan(plan, plans)
    batch = translate(store_path, changes) if needs_translation(changes) else changes
    result = apply_batch_changes(store_path, batch, expected_store_hash)
    return {"applied": result["applied"], "batch": result["batch"], "alerts": result["alerts"]}


def undo_changes(store_path: Path, steps: int = 1, batch_id: str | None = None) -> dict[str, Any]:
    """Undo a batch by id, or the last `steps` batches of the store's write journal."""
    report = undo_batches(store_path, steps=int(steps or 1), batch_id=batch_id)
    return {"undone": list(report.undone), "applied": [list(s) for s in report.saved], "remaining": report.remaining}
