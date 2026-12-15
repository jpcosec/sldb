"""The store a rule is evaluated over: its edge index, loaded once into the store's
`GraphBackend`, and which documents are the local store's own. The index holds the linked
stores, except for the rules' own evaluations (`rule_graph(store, None)`), which compose them
only when the rules may read them (`rule_reach`): otherwise the index is the store's own, and a
local document reads exactly as it would in the composed one.

`with_payload(node, payload)` is the same graph where `node` reads `payload` instead of its
projection (GO08: the payload a write is about to persist, or the subject a transition reads);
`with_edges(node, edges)` replaces the declared outgoing edges (`references` / `contains` of
origin `schema`) of `node` with `edges`, the ones the new payload declares; paths follow the
index's edges otherwise."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.edge_reading import load_edge_index
from sldb.stores.declared_store import backend_for
from sldb.stores.rules.rule_reach import needs_linked
from sldb.stores.rules.rule_graph_type import RuleGraph
from sldb.stores.open_store import open_store
from sldb.store.edge_index.node_ids import bare, kind
from sldb.store.graph.backend.index_view import authored_relations
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache


def rule_graph(store: str | Path | None, linked: bool | None = True) -> RuleGraph:
    """The store's graph with its linked stores, every document's projection loaded. With
    `linked` None (the rules' evaluations) they are composed only when the store's rules may
    read them (`rule_reach.needs_linked`); with False, never."""
    store_path = open_store(store, mode="readonly").store_path
    own = load_edge_index(store_path, False)
    local = _documents(own)
    relations = frozenset(authored_relations(own))
    if linked is None:
        graph = _loaded(own, local, relations, store_path, False)
        linked = needs_linked(graph)
        if not linked:
            return graph
    return _loaded(load_edge_index(store_path, True) if linked else own, local, relations, store_path, linked)


def reading(graph: RuleGraph, node: str) -> RuleGraph:
    """`graph`, or the store's graph with its linked stores when `node` is not a local document
    (a subject behind `alias:`): a rule on it reads what the composed index says."""
    return graph if graph.linked or node in graph.local or node in graph.relations else rule_graph(graph.store_path, True)


_GRAPHS = register_process_cache("stores.rules.rule_graph._GRAPHS", BoundedCache(max_entries=16))


def _loaded(index: Any, local: frozenset[str], relations: frozenset[str], store_path: Path, linked: bool) -> RuleGraph:
    """The graph over `index`, loaded once per index: `load_edge_index` shares one index while
    the shards hold, and a `RuleGraph` is immutable, so a process that reads the same store
    again (the resident, one board after another) reuses the loaded backend and its domains."""
    key = (str(store_path), linked)
    hit = _GRAPHS.get(key)
    if hit is not None and hit[0] is index and hit[1] == local and hit[2] == relations:
        return hit[3]
    backend = backend_for(store_path)
    backend.load(index, {**{bare(n.id): n.payload for n in index.nodes.values() if kind(n.id) == "document"}, **authored_relations(index)})
    graph = RuleGraph(backend, index, local, store_path, linked=linked, relations=relations)
    _GRAPHS[key] = (index, local, relations, graph)
    return graph


def _documents(index: Any) -> frozenset[str]:
    return frozenset(bare(n.id) for n in index.nodes.values() if kind(n.id) == "document")
