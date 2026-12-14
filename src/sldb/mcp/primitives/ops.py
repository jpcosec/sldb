"""The 24 primitives as methods: level, envelope and one JSON object in, over `sldb.api`.

The level is the operator's (the classic MCP levels, `sldb.mcp.mutability`), never a tool
argument: reads need 0, document and fact writes 1, and declaring or removing models 2.
The method answers the §1 envelope; refusals travel as `PrimitiveFailure` or as sldb's own
exceptions and `failure_for` classes them. A `store` field in the request, when present, must
name this server's store (its path or its project name): the server serves one store.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable
import sldb.api as api
import sldb.api.actor as actor_api

from ..mutability import CONTENT, READ, RULES, require, server_level
from . import changes, documents, graph, models
from .envelope import PrimitiveFailure, fail_envelope, failure_for, ok_envelope, revision_of, usage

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


class PrimitiveOps:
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

    def _call(self, command: str, fn: Callable[[Any, dict[str, Any]], dict[str, Any]], request: dict[str, Any]) -> dict[str, Any]:
        """Run one primitive: level first (before reading anything), then the operation, then the envelope."""
        try:
            require(self.level, LEVELS[command], command)
            if not isinstance(request, dict):
                raise usage("a primitive receives one JSON object")
            self._check_store_field(request)
            data = fn(self, request)
            return ok_envelope(self.store_row, revision_of(self.store_path), command, data)
        except PrimitiveFailure as error:
            return fail_envelope(command, error.error_type, error.message, error.exit_code, error.data)
        except Exception as error:
            error_type, message, exit_code, data = failure_for(error)
            return fail_envelope(command, error_type, message, exit_code, data)

    def facts_assert(self, request: dict[str, Any]) -> dict[str, Any]:
        """Assert facts: `{"facts": [{"r", "a", "b", ...}]}` -> `{"asserted": [ids]}`."""
        return self._call("facts_assert", graph.facts_assert, request)

    def facts_retract(self, request: dict[str, Any]) -> dict[str, Any]:
        """Retract facts by id or by `{r, a, b}` triple."""
        return self._call("facts_retract", graph.facts_retract, request)

    def nodes_read(self, request: dict[str, Any]) -> dict[str, Any]:
        """Read nodes with their facts and anchors when asked."""
        return self._call("nodes_read", graph.nodes_read, request)

    def navigate(self, request: dict[str, Any]) -> dict[str, Any]:
        """Walk the graph from a node, following relations up to a depth."""
        return self._call("navigate", graph.navigate, request)

    def query_execute(self, request: dict[str, Any]) -> dict[str, Any]:
        """Run a `where` or internal structured query over the store."""
        return self._call("query_execute", graph.query_execute, request)

    def documents_read(self, request: dict[str, Any]) -> dict[str, Any]:
        """Read one document: payload, Markdown or AST, optionally only some parts."""
        return self._call("documents_read", documents.documents_read, request)

    def documents_write(self, request: dict[str, Any]) -> dict[str, Any]:
        """Write a document's whole payload, creating it when untracked."""
        return self._call("documents_write", documents.documents_write, request)

    def documents_patch(self, request: dict[str, Any]) -> dict[str, Any]:
        """Set/remove dotted field paths of a tracked document."""
        return self._call("documents_patch", documents.documents_patch, request)

    def documents_untrack(self, request: dict[str, Any]) -> dict[str, Any]:
        """Detach a document from the store; its file stays."""
        return self._call("documents_untrack", documents.documents_untrack, request)

    def documents_delete(self, request: dict[str, Any]) -> dict[str, Any]:
        """Retire a document (needs `confirm`; the file only with `remove_file`)."""
        return self._call("documents_delete", documents.documents_delete, request)

    def text_extract(self, request: dict[str, Any]) -> dict[str, Any]:
        """Extract a payload from Markdown text under a model, without a store."""
        return self._call("text_extract", documents.text_extract, request)

    def text_render(self, request: dict[str, Any]) -> dict[str, Any]:
        """Render a payload to Markdown under a model, without writing."""
        return self._call("text_render", documents.text_render, request)

    def anchors_attach(self, request: dict[str, Any]) -> dict[str, Any]:
        """Record an anchor for a ref or selection and write its CodeAnchorDoc."""
        return self._call("anchors_attach", models.anchors_attach, request)

    def anchors_resolve(self, request: dict[str, Any]) -> dict[str, Any]:
        """Resolve anchors by id, document or target; loose is data, not an error."""
        return self._call("anchors_resolve", models.anchors_resolve, request)

    def models_declare(self, request: dict[str, Any]) -> dict[str, Any]:
        """Declare a model from JSON data, or a relation type with `kind: property`."""
        return self._call("models_declare", models.models_declare, request)

    def models_read(self, request: dict[str, Any]) -> dict[str, Any]:
        """Describe one model: shape, fields and template anchors."""
        return self._call("models_read", models.models_read, request)

    def models_remove(self, request: dict[str, Any]) -> dict[str, Any]:
        """Retire a model declaration (needs `confirm`)."""
        return self._call("models_remove", models.models_remove, request)

    def validate(self, request: dict[str, Any]) -> dict[str, Any]:
        """Findings by scope (doc, model, edges, store, roundtrip), each with its explanation."""
        return self._call("validate", models.validate, request)

    def transitions_apply(self, request: dict[str, Any]) -> dict[str, Any]:
        """Take one declared transition of a document."""
        return self._call("transitions_apply", models.transitions_apply, request)

    def changes_propose(self, request: dict[str, Any]) -> dict[str, Any]:
        """Plan changes without writing; rejections come as data."""
        return self._call("changes_propose", changes.changes_propose, request)

    def changes_apply(self, request: dict[str, Any]) -> dict[str, Any]:
        """Apply a proposed plan whole, or nothing."""
        return self._call("changes_apply", changes.changes_apply, request)

    def changes_undo(self, request: dict[str, Any]) -> dict[str, Any]:
        """Undo a batch by id, or the last batches of the write journal."""
        return self._call("changes_undo", changes.changes_undo, request)

    def search_text(self, request: dict[str, Any]) -> dict[str, Any]:
        """Search text in the store records or in the project files."""
        return self._call("search_text", documents.search_text, request)

    def projection_export(self, request: dict[str, Any]) -> dict[str, Any]:
        """Export the graph projection (node-link today)."""
        return self._call("projection_export", graph.projection_export, request)
