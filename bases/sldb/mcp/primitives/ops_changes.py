"""The change primitives as methods of `PrimitiveOps` (mixed in by `ops`): delegate to `changes`."""

from __future__ import annotations

from typing import Any

from . import changes


class ChangesOpsMixin:
    """Propose, apply and undo changes, over `changes`."""

    def changes_propose(self, request: dict[str, Any]) -> dict[str, Any]:
        """Plan changes without writing; rejections come as data."""
        return self._call("changes_propose", changes.changes_propose, request)

    def changes_apply(self, request: dict[str, Any]) -> dict[str, Any]:
        """Apply a proposed plan whole, or nothing."""
        return self._call("changes_apply", changes.changes_apply, request)

    def changes_undo(self, request: dict[str, Any]) -> dict[str, Any]:
        """Undo a batch by id, or the last batches of the write journal."""
        return self._call("changes_undo", changes.changes_undo, request)
