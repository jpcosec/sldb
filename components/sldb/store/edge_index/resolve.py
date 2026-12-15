"""The rules that span documents, applied when the index is composed (they cannot live in a
shard: they depend on other documents): an authored edge inherits its type's condition and
axis and, if the type is undirected, gets its reverse; an authored edge to nothing is
reported and left out; a declared reference is pointed at its document or reported apart
(`declared_resolution`); an alias edge to nothing is just left out. A RelationTypeDoc
is a `relation_type` node, not a document node, so an end written as its export id is first
moved onto that node."""

from __future__ import annotations

from typing import Any

from sldb.store.edge_index.declared_resolution import declared_with
from sldb.store.edge_index.node_ids import bare, is_file_node_id
from sldb.store.edge_index.resolve_context import ResolveContext, relation_types_of
from sldb.store.edge_index.unresolved_reference import UnresolvedReference
from sldb.store.models import EdgeNodeRecord, EdgeRecord

_DROPPED_IF_DANGLING = ("schema", "alias")


__all__ = ["relation_types_of", "resolved_with", "resolve_authored", "resolve_edges", "resolve_edges_reporting"]


def resolve_edges(nodes: dict[str, EdgeNodeRecord], edges: list[EdgeRecord]) -> tuple[list[EdgeRecord], list[str]]:
    """(the edges that hold, the problems found with authored ones)."""
    kept, problems, _ = resolve_edges_reporting(nodes, edges)
    return kept, problems


def resolve_edges_reporting(nodes: dict[str, EdgeNodeRecord], edges: list[EdgeRecord]) -> tuple[list[EdgeRecord], list[str], list[UnresolvedReference]]:
    """`resolve_edges`, plus the declared references that name no document (`declared_resolution`)."""
    return resolved_with(ResolveContext.of(nodes), edges)


def resolved_with(ctx: ResolveContext, edges: list[EdgeRecord]) -> tuple[list[EdgeRecord], list[str], list[UnresolvedReference]]:
    """`resolve_edges_reporting` over a `resolve_context.ResolveContext`. Each edge is mapped on
    its own, so applying it to consecutive slices and joining the results equals applying it
    to the whole list."""
    edges, unresolved = declared_with(ctx, _onto_relation_type_nodes(ctx.moved, edges))
    kept, problems = _apply_rules(ctx.nodes, edges, ctx.relation_types)
    return kept, problems, unresolved


def _apply_rules(nodes: Any, edges: list[EdgeRecord], relation_types: dict[str, dict[str, Any]]) -> tuple[list[EdgeRecord], list[str]]:
    kept: list[EdgeRecord] = []
    problems: list[str] = []
    for e in edges:
        if e.metadata.get("origin") == "relation_doc":
            kept += _authored(e, nodes, relation_types.get(e.relation) or {}, problems)
        elif e.target in nodes or e.metadata.get("origin") not in _DROPPED_IF_DANGLING:
            kept.append(e)
    return kept, problems


def resolve_authored(e: EdgeRecord, nodes: dict[str, EdgeNodeRecord]) -> tuple[list[EdgeRecord], list[str]]:
    """What one authored edge becomes once composed against `nodes` (the rules the index
    applies): its edges (with the type's condition, axis and reverse) and the problems found."""
    problems: list[str] = []
    return _authored(e, nodes, relation_types_of(nodes).get(e.relation) or {}, problems), problems


def _authored(e: EdgeRecord, nodes: Any, rt: dict[str, Any], problems: list[str]) -> list[EdgeRecord]:
    if _missing_end(e, nodes, problems):
        return []
    meta = {**e.metadata, "condition": e.metadata.get("condition") or rt.get("condition", ""), "axis": rt.get("axis", "")}
    forward = EdgeRecord(source=e.source, target=e.target, relation=e.relation, metadata=meta)
    if rt.get("direction") != "undirected":
        return [forward]
    return [forward, EdgeRecord(source=e.target, target=e.source, relation=e.relation, metadata={**meta, "reverse": True})]


def _missing_end(e: EdgeRecord, nodes: Any, problems: list[str]) -> bool:
    """Name the first end `e` has that is not a tracked document (`file` ends hold by being
    named); True when one is missing, so the edge is refused."""
    for end, node_id in (("source", e.source), ("target", e.target)):
        if node_id not in nodes and not is_file_node_id(node_id):
            export_id = node_id[len("sldb://document/"):] if node_id.startswith("sldb://document/") else bare(node_id)
            problems.append(f"relation '{e.metadata.get('relation_doc')}': {end} '{export_id}' is not a tracked document")
            return True
    return False


def _onto_relation_type_nodes(moved: dict[str, str], edges: list[EdgeRecord]) -> list[EdgeRecord]:
    """Edges whose end is a RelationTypeDoc's export id, pointed at its `relation_type` node
    (`moved`, `resolve_context.moved_of`).

    A reference field holding `RelationTypeDoc:<doc>` names a tracked document, but the index
    holds that document as `sldb://relation_type/<payload name>`, so the edge used to dangle
    and be dropped in silence while `doc_exists` said the target was there.
    """
    if not moved:
        return edges
    return [_moved(e, moved) for e in edges]


def _moved(e: EdgeRecord, moved: dict[str, str]) -> EdgeRecord:
    if e.source not in moved and e.target not in moved:
        return e
    return e.model_copy(update={"source": moved.get(e.source, e.source), "target": moved.get(e.target, e.target)})
