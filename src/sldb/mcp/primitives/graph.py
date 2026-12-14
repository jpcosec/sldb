"""The graph kernel: `facts_assert/retract`, `nodes_read`, `navigate`, `query_execute`, `projection_export`.

A fact is the proposition `{r, a, b}` of the semantic model: asserting one creates its authored
`RelationDoc` through a batch (so edge validation and the write journal apply as everywhere),
retracting one deletes that `RelationDoc`. `navigate` walks the edge index breadth-first and never
answers a silent empty: its `scope` says how far it looked. `query_execute` serves the `where`
dialect over document payloads and the internal `datalog` dialect as a structured query over the
graph index; SPARQL is the portable surface of the decision, and until an engine serves it here it
answers an explicit rejection instead of a guess.
"""

from __future__ import annotations

from typing import Any
import sldb.api as api
import sldb.api.graph as graph

from ..addresses import node_or_document
from .changes import apply_changes, translate
from .envelope import missing, rejected, require, scope, usage


def _edge_rows(ctx: Any, address: str, relation: str | None) -> list[dict[str, Any]]:
    return [e.model_dump(mode="json") for e in api.edges_from(ctx.store_path, address, relation)]


def _node(ctx: Any, ref: str, include: list[str]) -> dict[str, Any]:
    address = node_or_document(ref)
    node = api.edge_node(ctx.store_path, address)
    if node is None:
        raise missing(f"the edge index has no node {address}", {"node": ref})
    row: dict[str, Any] = {"id": node.id, "facts": _edge_rows(ctx, address, None) if "facts" in include else []}
    if "anchors" in include:
        row["anchors"] = api.anchors_covering(ctx.store_path, ref) if not ref.startswith("sldb://") else []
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


def facts_retract(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Retract facts by `RelationDoc` id or by `{r, a, b}` triple; the authored edge is deleted."""
    names: list[str] = []
    for item in request.get("facts") or []:
        if isinstance(item, dict):
            names.append(_relation_doc_of(ctx, item))
        else:
            names.append(str(item).split(":")[-1])
    if not names:
        raise usage("`facts_retract` needs `facts` (ids or `{r, a, b}` triples)")
    changes = [{"id": name, "action": "delete", "model": "RelationDoc"} for name in names]
    result = apply_changes(ctx, changes)
    if result["rejections"]:
        raise rejected("retracting a fact was rejected", {"rejections": result["rejections"]})
    return {"retracted": [f"RelationDoc:{name}" for name in names], "batch": result["batch"]}


def _matches(ctx: Any, address: str, where: str) -> bool:
    if not where:
        return True
    try:
        payload: dict[str, Any] = {}
        if address.startswith("sldb://document/"):
            ref = address.removeprefix("sldb://document/")
            payload = dict(api.runtime_document(ctx.store_path, None, ref.replace(":", "/", 1)).payload)
        return api.where_matches(where, payload)
    except Exception:
        return False


def navigate(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Walk from a node following relations up to `depth`, breadth-first, optionally filtered by `where`."""
    require(request, "from")
    start = node_or_document(str(request["from"]))
    if api.edge_node(ctx.store_path, start) is None:
        raise missing(f"the edge index has no node {start}", {"from": request["from"]})
    follow = set(request.get("follow") or [])
    depth, limit = int(request.get("depth") or 1), int(request.get("limit") or 200)
    where = request.get("where") or ""
    seen, frontier, edges = {start}, [start], []
    for _ in range(depth):
        nxt = []
        for address in frontier:
            for edge in api.edges_from(ctx.store_path, address, None):
                row = edge.model_dump(mode="json")
                if follow and edge.relation not in follow:
                    continue
                edges.append(row)
                if edge.target not in seen and _matches(ctx, edge.target, where):
                    seen.add(edge.target)
                    nxt.append(edge.target)
        frontier = nxt
        if len(seen) > limit:
            nodes = sorted(seen)[:limit]
            return {"nodes": nodes, "edges": edges[:limit], "scope": scope(len(seen), complete=False, truncated=True)}
        if not frontier:
            break
    return {"nodes": sorted(seen), "edges": edges, "scope": scope(len(seen))}


def query_execute(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Run a query: `where` over document payloads, `datalog` as a structured graph query, `sparql` rejected for now."""
    require(request, "query")
    dialect, query = request.get("dialect") or "where", request["query"]
    limit = int(request.get("limit") or 200)
    if dialect == "sparql":
        raise rejected("this engine does not serve SPARQL yet; use dialect `where` or `datalog`", {"dialect": dialect})
    if dialect == "where":
        if request.get("vars"):
            rows = [r for r in api.select_documents(ctx.store_path, {})
                    if api.where_matches(str(query), dict(api.runtime_document(ctx.store_path, None, f"{r['model']}/{r['name']}").payload), request["vars"])]
        else:
            rows = api.select_documents(ctx.store_path, {"where": str(query)})
        return {"rows": rows[:limit], "scope": scope(len(rows), complete=len(rows) <= limit, truncated=len(rows) > limit)}
    if dialect == "datalog":
        if not isinstance(query, dict):
            raise rejected("the internal dialect is a structured query object (`{filters, relations, scope?}`)", {"dialect": dialect})
        rows = [n.model_dump(mode="json") for n in graph.execute_query(ctx.store_path, graph.StructuredQuery(**query))][:limit]
        return {"rows": rows, "scope": scope(len(rows), complete=len(rows) < limit, truncated=len(rows) >= limit)}
    raise usage(f"`dialect` is where|datalog|sparql, not {dialect!r}", {"dialect": dialect})


def projection_export(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Export the graph as node-link JSON; other formats answer an explicit rejection until served."""
    fmt = request.get("format") or "node-link"
    if fmt != "node-link":
        raise rejected(f"format {fmt!r} is not served by this engine; `node-link` is", {"format": fmt})
    snap = graph.snapshot_from_index(api.load_edge_index(ctx.store_path))
    data = snap.model_dump(mode="json")
    include = set(request.get("include") or ["facts", "provenance"])
    return {"format": fmt, "content": data, "include": sorted(include)}
