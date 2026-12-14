"""`changes_propose`, `changes_apply` and `changes_undo`: plan without writing, apply whole, undo.

A change is one JSON object in the form `sldb.api.apply_batch` takes
(`{id, action: create|update|delete, model?, payload?, path?, expected_version?, expected_source_hash?}`),
or the typed forms the classic MCP write tools take (`create`/`update`/`delete` with `model` and
`name`, `assert_edge`/`retract_edge` for authored edges, a fact `{r, a, b}` for `assert_edge`).
`changes_propose` translates and plans with `sldb.api.plan_batch` and writes nothing; the plan it
answers is the list `changes_apply` takes back, and the server also remembers it by the batch id
`plan_batch` reports, for the process's lifetime.
"""

from __future__ import annotations

import copy
import re
from typing import Any
import sldb.api as api

from .envelope import missing, rejected, require, usage


def _slug(*parts: Any) -> str:
    text = "-".join(str(p) for p in parts if p)
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", text).strip("-") or "change"


def _edge_change(change: dict[str, Any]) -> dict[str, Any]:
    """An asserted edge as the `RelationDoc` create `apply_batch` takes."""
    source = change.get("source") or change.get("a")
    target = change.get("target") or change.get("b")
    relation = change.get("relation_type") or change.get("relation") or change.get("r")
    if not (source and target and relation):
        raise usage("an edge fact needs `r`/`relation_type`, `a`/`source` and `b`/`target`", {"change": change})
    name = change.get("name") or _slug(source, relation, target)
    payload = {"title": change.get("title") or f"{source} {relation} {target}", "source_id": source, "target_id": target,
               "relation_type": relation, "condition": change.get("condition", ""), "attributes": change.get("attributes") or {}, "notes": change.get("notes", "")}
    return {"id": name, "action": "create", "model": "RelationDoc", "payload": payload, **({"path": change["path"]} if change.get("path") else {})}


def _typed_change(ctx: Any, change: dict[str, Any]) -> dict[str, Any]:
    """One typed change (the classic write forms) as a batch change."""
    action = change.get("action")
    if action in (None, "assert_edge") and (change.get("r") or change.get("relation_type")):
        return _edge_change(change)
    if action == "retract_edge":
        return {"id": change.get("name") or change.get("id"), "action": "delete", "model": "RelationDoc"}
    if action == "create":
        return {"id": change.get("name") or change.get("id"), "action": "create", "model": change.get("model"),
                "payload": change.get("payload"), **({k: change[k] for k in ("path", "expected_version", "expected_source_hash") if change.get(k) is not None})}
    if action == "update":
        name, model = change.get("name") or change.get("id"), change.get("model")
        row: dict[str, Any] = {"id": name, "action": "update", "model": model}
        if change.get("payload") is not None:
            row["payload"] = change["payload"]
        elif change.get("fields"):
            payload = copy.deepcopy(api.runtime_document(ctx.store_path, None, f"{model}/{name}").payload)
            for path, value in change["fields"].items():
                api.deep_set(payload, path, value, create=True)
            row["payload"] = payload
        return {**row, **({k: change[k] for k in ("expected_version", "expected_source_hash") if change.get(k) is not None})}
    if action == "delete":
        return {"id": change.get("name") or change.get("id"), "action": "delete", "model": change.get("model"),
                **({k: change[k] for k in ("expected_version", "expected_source_hash") if change.get(k) is not None})}
    if action in ("create", "update", "delete"):
        return change
    if change.get("id") and change.get("action") in ("create", "update", "delete"):
        return change
    raise usage(f"a change carries an action (`create|update|delete|assert_edge|retract_edge`), not {change!r}", {"change": change})


def translate(ctx: Any, changes: Any) -> list[dict[str, Any]]:
    """Every requested change as a batch change `apply_batch` takes."""
    if not isinstance(changes, list) or not changes:
        raise usage("`changes` is a non-empty list of changes")
    translated = [_typed_change(ctx, dict(c)) for c in changes]
    for change in translated:
        if not change.get("id") or change.get("action") not in ("create", "update", "delete"):
            raise usage(f"a batch change needs `id` and an action, not {change!r}", {"change": change})
    return translated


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


def _needs_translation(plan: Any) -> bool:
    return isinstance(plan, list) and any(isinstance(c, dict) and (c.get("r") or c.get("action") in ("assert_edge", "retract_edge") or (c.get("name") and "fields" in c)) for c in plan)


def changes_undo(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Undo a batch by id, or the last `steps` batches of the store's write journal."""
    try:
        report = api.undo_batches(ctx.store_path, steps=int(request.get("steps") or 1), batch_id=request.get("batch") or request.get("batch_id"))
    except api.NothingToUndo as error:
        raise missing(str(error), {"remaining": getattr(error, "remaining", 0)}) from error
    return {"undone": list(report.undone), "applied": [list(s) for s in report.saved], "remaining": report.remaining}
