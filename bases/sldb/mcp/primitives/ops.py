"""The 24 primitives as methods: level, envelope and one JSON object in, over `sldb.api`.

The level is the operator's (the classic MCP levels, `sldb.mcp.mutability`), never a tool
argument: reads need 0, document and fact writes 1, and declaring or removing models 2.
`PrimitiveOps` holds the store, the level and the actor, runs each call through `_call`
(level first, then the operation, then the envelope) and inherits the 24 delegating
methods from the mixins in `ops_graph`, `ops_documents`, `ops_models` and `ops_changes`.
A `store` field in the request, when present, must name this server's store.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable
import sldb.api as api
import sldb.stores.documents.actor as actor_api

from ..mutability import CONTENT, READ, RULES, require, server_level
from .envelope import PrimitiveFailure, fail_envelope, failure_for, ok_envelope, revision_of, usage
from .ops_changes import ChangesOpsMixin
from .ops_documents import DocumentsOpsMixin
from .ops_graph import GraphOpsMixin
from .ops_models import ModelsOpsMixin

PRIMITIVE_NAMES = (
    "facts_assert", "facts_retract", "nodes_read", "navigate", "query_execute",
    "documents_read", "documents_write", "documents_patch", "documents_untrack", "documents_delete",
    "text_extract", "text_render", "anchors_attach", "anchors_resolve",
    "models_declare", "models_read", "models_remove", "validate", "transitions_apply",
    "changes_propose", "changes_apply", "changes_undo", "search_text", "projection_export",
)

LEVELS: dict[str, int] = {
    **{name: READ for name in ("nodes_read", "navigate", "query_execute", "documents_read", "text_extract", "text_render", "anchors_resolve", "models_read", "validate", "changes_propose", "search_text", "projection_export")},
    **{name: CONTENT for name in ("facts_assert", "facts_retract", "documents_write", "documents_patch", "documents_untrack", "documents_delete", "anchors_attach", "transitions_apply", "changes_apply", "changes_undo")},
    **{name: RULES for name in ("models_declare", "models_remove")},
}

DEFAULT_ACTOR = "agent:sldb-primitives"


class PrimitiveOps(GraphOpsMixin, DocumentsOpsMixin, ModelsOpsMixin, ChangesOpsMixin):
    """One store, one level, one actor: the 24 operations of the catalog as envelope methods."""

    def __init__(self, store: str | Path, level: int = READ, actor: str | None = None) -> None:
        self.level = server_level(level)
        location = api.open_store(Path(store), mode="readonly" if self.level == READ else "default")
        self.store_path, self.project_root = location.store_path, location.project_root
        self.actor = actor or DEFAULT_ACTOR
        actor_api.set_actor(self.actor)
        self.plans: dict[str, list[dict[str, Any]]] = {}

    @property
    def store_row(self) -> dict[str, Any]:
        return {"name": self.project_root.name, "path": str(self.store_path)}

    def _check_store_field(self, request: dict[str, Any]) -> None:
        named = request.get("store")
        if named is None:
            return
        if str(named) not in (str(self.store_path), self.project_root.name, self.store_path.name):
            raise usage(f"this server serves {self.store_path} only; the request names {named!r}", {"store": named})

    def _execute(self, command: str, fn: Callable[[Any, dict[str, Any]], dict[str, Any]], request: dict[str, Any]) -> dict[str, Any]:
        require(self.level, LEVELS[command], command)
        if not isinstance(request, dict):
            raise usage("a primitive receives one JSON object")
        self._check_store_field(request)
        data = fn(self, request)
        return ok_envelope(self.store_row, revision_of(self.store_path), command, data)

    def _call(self, command: str, fn: Callable[[Any, dict[str, Any]], dict[str, Any]], request: dict[str, Any]) -> dict[str, Any]:
        """Run one primitive: level first (before reading anything), then the operation, then the envelope."""
        try:
            return self._execute(command, fn, request)
        except PrimitiveFailure as error:
            return fail_envelope(command, error.error_type, error.message, error.exit_code, error.data)
        except Exception as error:
            error_type, message, exit_code, data = failure_for(error)
            return fail_envelope(command, error_type, message, exit_code, data)
