"""`changes_propose`, `changes_apply` and `changes_undo`: plan without writing, apply whole, undo.

Thin MCP wrappers over the one implementation in `sldb.api.changes_ops`, which
`serve`'s HTTP routes call too: a malformed request is a usage refusal here, a
verdict-shaped refusal there, but the operation (and its refusals from the
store) is the same. `changes_propose` plans with `sldb.api.plan_batch` and
writes nothing; the plan it answers is the list `changes_apply` takes back, and
the server also remembers it by the batch id `plan_batch` reports, for the
process's lifetime.
"""

from __future__ import annotations

from typing import Any

from sldb.api.change_translation import ChangeUsageError
from sldb.api.changes_ops import UnknownPlanError
from sldb.api.changes_ops import apply_batch_changes, apply_changes as _apply_changes, propose_changes as _propose_changes, undo_changes as _undo_changes
from sldb.stores.documents.nothing_to_undo import NothingToUndo

from .change_translation import translate
from .envelope import missing, require, usage

__all__ = ["apply_changes", "changes_apply", "changes_propose", "changes_undo", "translate"]


def apply_changes(ctx: Any, changes: list[dict[str, Any]], expected_store_hash: str | None = None) -> dict[str, Any]:
    """`sldb.api.apply_batch` on translated changes: whole, or nothing and the cause (as an exception)."""
    return apply_batch_changes(ctx.store_path, changes, expected_store_hash)


def changes_propose(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Plan the changes without writing (`sldb.api.plan_batch`); rejections come as data."""
    require(request, "changes")
    try:
        return _propose_changes(ctx.store_path, request["changes"], ctx.plans, request.get("checks"))
    except ChangeUsageError as error:
        raise usage(str(error)) from error


def changes_apply(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Apply a plan (the list `changes_propose` answered, or its batch id) whole, or nothing."""
    plan = request.get("plan") or request.get("changes")
    try:
        return _apply_changes(ctx.store_path, plan, ctx.plans, request.get("expected_store_hash"))
    except UnknownPlanError as error:
        raise missing(str(error), {"batch": plan}) from error
    except ChangeUsageError as error:
        raise usage(str(error)) from error


def changes_undo(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Undo a batch by id, or the last `steps` batches of the store's write journal."""
    try:
        return _undo_changes(ctx.store_path, int(request.get("steps") or 1), request.get("batch") or request.get("batch_id"))
    except NothingToUndo as error:
        raise missing(str(error), {"remaining": getattr(error, "remaining", 0)}) from error
