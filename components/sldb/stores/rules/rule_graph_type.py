"""The `RuleGraph` type: one store's edge index loaded into its `GraphBackend`, which documents
are the local store's own, and the per-node payload and edge overrides a write or a transition
evaluates against (`with_payload`, `with_edges`). `rule_graph` (the module) loads it."""


from __future__ import annotations

from dataclasses import dataclass, replace
from functools import cached_property
from pathlib import Path
from typing import Any

from sldb.stores.rules.rule_view import declared_view, unindexed
from sldb.store.edge_index.node_ids import bare, kind
from sldb.store.graph.backend.index_view import index_view
from sldb.store.graph.language.predicate_api import node_finding
from sldb.store.graph.language.predicate_view import with_node


@dataclass(frozen=True)
class RuleGraph:
    """`eval` over one store: `holds` is the finding of a predicate on one document."""

    backend: Any
    index: Any
    local: frozenset[str]
    store_path: Path
    override: tuple[str, dict[str, Any]] | None = None
    linked: bool = True
    declared: tuple[str, tuple[Any, ...]] | None = None
    relations: frozenset[str] = frozenset()  # the local store's authored edges (`RelationDoc:<name>`), elements of the view but not documents of `local`

    def holds(self, predicate: str, node: str) -> dict[str, Any]:
        """The eval finding (node, holds, clause, seen) of `predicate` on the document `node`."""
        if self.override is None or node != self.override[0]:
            return self.backend.eval(predicate, node)[0]
        view, item = self.located(node)
        return node_finding(predicate, view, item)

    def located(self, node: str) -> tuple[dict[str, Any], dict[str, Any]]:
        """The graph view and the element of `node` an evaluation reads (the override's payload)."""
        known = self._view["node"](node) or unindexed(self.store_path, node)
        if self.override is None or node != self.override[0]:
            return self._view, known
        item = {**known, "payload": self.override[1]}
        return with_node(declared_view(self._view, self.declared), item), item

    def with_payload(self, node: str, payload: dict[str, Any]) -> "RuleGraph":
        """This graph, with `node` reading `payload` (its model and edges stay the index's)."""
        return replace(self, override=(node, payload))

    def with_edges(self, node: str, edges: list[Any]) -> "RuleGraph":
        """This graph, where the declared outgoing edges of `node` are `edges` (the payload's)."""
        return replace(self, declared=(node, tuple(edges)))

    @cached_property
    def index_documents(self) -> list[str]:
        """Every document of the index (the linked stores' too when `linked`), by export id."""
        return [bare(n.id) for n in self.index.nodes.values() if kind(n.id) == "document"]

    @cached_property
    def origins(self) -> dict[str, frozenset[str]]:
        """The models the store inherits, by owner alias (`linked_rules.origins`)."""
        from sldb.stores.rules.linked_rules import origins

        return origins(self.store_path)

    @cached_property
    def _view(self) -> dict[str, Any]:
        return index_view(self.index)

    @cached_property
    def _domains(self) -> dict[str, list[str]]:
        return {}

    def domain(self, predicate: str) -> list[str]:
        """The local documents `predicate` holds on, over its domain (rules-language.md §6).
        Evaluated once per graph: it reads the backend only, never the override, and a pass
        that checks many documents (a board, one transition per task) asks the same
        predicates (`rules_of`) of the same graph each time."""
        if predicate not in self._domains:
            self._domains[predicate] = [f["node"] for f in self.backend.eval(predicate) if f["holds"] == "true" and (f["node"] in self.local or f["node"] in self.relations)]
        return list(self._domains[predicate])

    def semantics(self, node: str) -> dict[str, Any]:
        """What the index records of a document: its name, model and path."""
        record = self.index.node(node)
        return dict(record.semantics) if record is not None else {}

    def payload(self, node: str) -> dict[str, Any]:
        record = self.index.node(node)
        if record is not None:
            return dict(record.payload)
        known = self._view["node"](node)  # an authored edge: its element in the view carries its payload
        return dict(known["payload"]) if known is not None else {}
