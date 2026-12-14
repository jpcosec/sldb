"""`changes_propose`, `changes_apply` and `changes_undo`: plan without writing, apply whole, undo.

A change is one JSON object in the form `sldb.api.apply_batch` takes, or a typed
form the classic MCP write tools take; `change_translation.translate` turns every
requested change into the batch form. `changes_propose` plans with
`sldb.api.plan_batch` and writes nothing; the plan it answers is the list
`changes_apply` takes back, and the server also remembers it by the batch id
`plan_batch` reports, for the process's lifetime.
"""

from __future__ import annotations

from typing import Any
import sldb.api as api

from .change_translation import translate
from .envelope import missing, require, usage

__all__ = ["apply_changes", "changes_apply", "changes_propose", "changes_undo", "translate"]


def apply_changes(ctx: Any, changes: list[dict[str, Any]], expected_store_hash: str | None = None) -> dict[str, Any]:
    """`sldb.api.apply_batch` on translated changes: whole, or nothing and the cause (as an exception)."""
    report = api.apply_batch(ctx.store_path, changes, expected_store_hash=expected_store_hash)
    return {"applied": list(report.saved), "batch": report.batch_id, "alerts": [a.as_dict() if hasattr(a, "as_dict") else a for a in report.alerts], "rejections": report.rejections}


def changes_propose(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Plan the changes without writing (`sldb.api.plan_batch`); rejections come as data."""
    require(request, "changes")
    plan = translate(ctx, request["changes"])
    report = api.plan_batch(ctx.store_path, plan)
    batch_id = str(report.batch_id) if report.batch_id else f"plan-{len(ctx.plans) + 1}"
    ctx.plans[batch_id] = plan
    return {"plan": plan, "rejections": report.rejections, "batch": batch_id, "checks": request.get("checks") or []}


def _needs_translation(plan: Any) -> bool:
    return isinstance(plan, list) and any(isinstance(c, dict) and (c.get("r") or c.get("action") in ("assert_edge", "retract_edge") or (c.get("name") and "fields" in c)) for c in plan)


def changes_apply(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Apply a plan (the list `changes_propose` answered, or its batch id) whole, or nothing."""
    plan = request.get("plan") or request.get("changes")
    if isinstance(plan, str):
        if plan not in ctx.plans:
            raise missing(f"no plan with batch id {plan!r} was proposed in this server process", {"batch": plan})
        plan = ctx.plans[plan]
    if not plan:
        raise usage("`changes_apply` needs `plan` (a list of changes, or the batch id of a proposal)")
    result = apply_changes(ctx, translate(ctx, plan) if _needs_translation(plan) else plan, request.get("expected_store_hash"))
    return {"applied": result["applied"], "batch": result["batch"], "alerts": result["alerts"]}


def changes_undo(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Undo a batch by id, or the last `steps` batches of the store's write journal."""
    try:
        report = api.undo_batches(ctx.store_path, steps=int(request.get("steps") or 1), batch_id=request.get("batch") or request.get("batch_id"))
    except api.NothingToUndo as error:
        raise missing(str(error), {"remaining": getattr(error, "remaining", 0)}) from error
    return {"undone": list(report.undone), "applied": [list(s) for s in report.saved], "remaining": report.remaining}
