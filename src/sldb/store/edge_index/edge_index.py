"""The composed edge index: every node and edge of a store (and its linked stores), in memory."""

from __future__ import annotations

from pydantic import BaseModel, Field, PrivateAttr, model_validator

from sldb.store.edge_index.edge_problem import ENDPOINT_NOT_A_NODE, EdgeProblem, edge_problem
from sldb.store.edge_index.node_ids import as_node_id
from sldb.store.edge_index.unresolved_reference import UnresolvedReference
from sldb.store.models import EdgeNodeRecord, EdgeRecord

__all__ = ["ENDPOINT_NOT_A_NODE", "EdgeIndex", "EdgeProblem", "edge_problem"]


class EdgeIndex(BaseModel):
    """What the shards say, composed: the one door for reading edges. Ids are node ids
    (`sldb://document/Model:name`...); a bare export id `Model:name` is read as its document's."""

    nodes: dict[str, EdgeNodeRecord] = Field(default_factory=dict, description="Every node by id; the same id contributed twice is one node.")
    edges: list[EdgeRecord] = Field(default_factory=list, description="Every edge, cross-document rules applied (inherited conditions, reverse edges, edges to nothing dropped).")
    problems: list[str] = Field(default_factory=list, description="Authored edges left out because an endpoint is not a node; reported, never stored.")
    problem_details: list[EdgeProblem] = Field(default_factory=list, description="`problems`, one EdgeProblem per entry and in its order: {kind, document, detail}.")
    stale: list[str] = Field(default_factory=list, description="Export ids of tracked documents whose shard is missing, built from another hash_c or EDGE_INDEX_VERSION, from a file since edited outside sldb, or under another contract_signature of the model: `sldb stores update` (update_store_indexes) brings them current; `sldb edges rebuild` only rebuilds shards from the hashes the store already recorded.")
    payload_fields: dict[str, list[str]] = Field(default_factory=dict, description="Per model, the fields a `payload` facet filter may name (`ModelEdges.projected_fields`); a filter naming none of them is rejected.")
    unresolved_references: list[UnresolvedReference] = Field(default_factory=list, description="Declared reference and containment values that name no document; inspected, never stored as edges.")
    _out: dict[str, list[EdgeRecord]] | None = PrivateAttr(default=None)
    _in: dict[str, list[EdgeRecord]] | None = PrivateAttr(default=None)

    @model_validator(mode="after")
    def _details_follow_problems(self) -> "EdgeIndex":
        """`problem_details` is derived from `problems` wherever the index is built (composed,
        or read back from a composed index saved before the field existed)."""
        if [d.detail for d in self.problem_details] != self.problems:
            self.problem_details = [edge_problem(p) for p in self.problems]
        return self

    def edges_from(self, node_id: str, relation: str | None = None) -> list[EdgeRecord]:
        """Edges leaving `node_id`, of one relation or of all."""
        self._ensure_maps()
        return [e for e in (self._out or {}).get(as_node_id(node_id), []) if relation in (None, e.relation)]

    def edges_to(self, node_id: str, relation: str | None = None) -> list[EdgeRecord]:
        """Edges pointing at `node_id`, of one relation or of all."""
        self._ensure_maps()
        return [e for e in (self._in or {}).get(as_node_id(node_id), []) if relation in (None, e.relation)]

    def node(self, node_id: str) -> EdgeNodeRecord | None:
        """The node with that id (or that export id), None when the index has none."""
        return self.nodes.get(as_node_id(node_id))

    def nodes_of_type(self, node_type: str) -> list[EdgeNodeRecord]:
        """Nodes of one class, sorted by id; a document's class is its model's name."""
        return sorted((n for n in self.nodes.values() if n.node_type == node_type), key=lambda n: n.id)

    def use_maps(self, out: dict[str, list[EdgeRecord]], into: dict[str, list[EdgeRecord]]) -> None:
        """Adjacency the composer already holds for exactly these edges (`edge_maps`), in their order."""
        self._out, self._in = out, into

    def _ensure_maps(self) -> None:
        if self._out is not None:
            return
        from sldb.store.edge_index.edge_maps import adjacency

        self._out, self._in = adjacency(self.edges)
