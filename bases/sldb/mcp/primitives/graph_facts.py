"""The graph kernel's facts and nodes: `facts_assert/retract`, `nodes_read`.

A fact is the proposition `{r, a, b}` of the semantic model: asserting one creates its authored
`RelationDoc` through a batch (so edge validation and the write journal apply as everywhere),
retracting one deletes that `RelationDoc`.
"""

from __future__ import annotations

from typing import Any
import sldb.api as api

from ..addresses import node_or_document
from .changes import apply_changes, translate
from .envelope import missing, rejected, require, scope, usage
from sldb.store.edge_index.node_id_reading import kind


def _edge_rows(ctx: Any, address: str, relation: str | None) -> list[dict[str, Any]]:
    return [e.model_dump(mode="json") for e in api.edges_from(ctx.store_path, address, relation)]


def _node(ctx: Any, ref: str, include: list[str]) -> dict[str, Any]:
    address = node_or_document(ref)
    node = api.edge_node(ctx.store_path, address)
    if node is None:
        raise missing(f"the edge index has no node {address}", {"node": ref})
    row: dict[str, Any] = {"id": node.id, "facts": _edge_rows(ctx, address, None) if "facts" in include else []}
    if "anchors" in include:
        row["anchors"] = api.anchors_covering(ctx.store_path, ref) if kind(ref) is None else []
    return row


def nodes_read(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Read nodes by address or document ref, with their outgoing facts and anchors when asked."""
    require(request, "nodes")
    include = request.get("include") or []
    nodes = [_node(ctx, str(ref), include) for ref in request["nodes"]]
    return {"nodes": nodes, "scope": scope(len(nodes))}


def facts_assert(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Assert facts (`{r, a, b}` triples) as authored edges, whole or nothing."""
    require(request, "facts")
    changes = translate(ctx, request["facts"])
    result = apply_changes(ctx, changes)
    if result["rejections"]:
        raise rejected("a fact does not hold against its relation type", {"rejections": result["rejections"]})
    return {"asserted": [f"{c['model']}:{c['id']}" for c in changes], "batch": result["batch"], "alerts": result["alerts"]}


def _relation_doc_of(ctx: Any, fact: dict[str, Any]) -> str:
    """The `RelationDoc` name that carries the fact `{r, a, b}`, or why there is none."""
    source, target, relation = fact.get("a") or fact.get("source"), fact.get("b") or fact.get("target"), fact.get("r") or fact.get("relation_type")
    for edge in api.edges_from(ctx.store_path, node_or_document(str(source)), relation):
        if edge.target == node_or_document(str(target)) and (edge.metadata or {}).get("relation_doc"):
            return str(edge.metadata["relation_doc"]).split(":")[-1]
    raise missing("no authored edge carries that fact", {"fact": fact})


def _retract_names(ctx: Any, request: dict[str, Any]) -> list[str]:
    names: list[str] = []
    for item in request.get("facts") or []:
        names.append(_relation_doc_of(ctx, item) if isinstance(item, dict) else str(item).split(":")[-1])
    if not names:
        raise usage("`facts_retract` needs `facts` (ids or `{r, a, b}` triples)")
    return names


def facts_retract(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Retract facts by `RelationDoc` id or by `{r, a, b}` triple; the authored edge is deleted."""
    names = _retract_names(ctx, request)
    changes = [{"id": name, "action": "delete", "model": "RelationDoc"} for name in names]
    result = apply_changes(ctx, changes)
    if result["rejections"]:
        raise rejected("retracting a fact was rejected", {"rejections": result["rejections"]})
    return {"retracted": [f"RelationDoc:{name}" for name in names], "batch": result["batch"]}
