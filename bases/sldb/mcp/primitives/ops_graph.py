"""The graph primitives as methods of `PrimitiveOps` (mixed in by `ops`): delegate to `graph`."""

from __future__ import annotations

from typing import Any

from . import graph


class GraphOpsMixin:
    """Facts, nodes, navigation, queries and projection, over `graph`."""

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

    def projection_export(self, request: dict[str, Any]) -> dict[str, Any]:
        """Export the graph projection (node-link today)."""
        return self._call("projection_export", graph.projection_export, request)
