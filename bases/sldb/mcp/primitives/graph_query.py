"""`query_execute` and `projection_export`: the `where` and internal `datalog` dialects over the graph."""

from __future__ import annotations

from typing import Any
import sldb.api as api
import sldb.edges.graph as graph

from .envelope import rejected, require, scope, usage


def _where_rows(ctx: Any, query: Any, variables: Any) -> list[dict[str, Any]]:
    if not variables:
        return api.select_documents(ctx.store_path, {"where": str(query)})
    rows = []
    for row in api.select_documents(ctx.store_path, {}):
        payload = dict(api.runtime_document(ctx.store_path, None, f"{row['model']}/{row['name']}").payload)
        if api.where_matches(str(query), payload, variables):
            rows.append(row)
    return rows


def _where_result(ctx: Any, query: Any, request: dict[str, Any], limit: int) -> dict[str, Any]:
    rows = _where_rows(ctx, query, request.get("vars"))
    return {"rows": rows[:limit], "scope": scope(len(rows), complete=len(rows) <= limit, truncated=len(rows) > limit)}


def _datalog_result(ctx: Any, query: Any, limit: int) -> dict[str, Any]:
    if not isinstance(query, dict):
        raise rejected("the internal dialect is a structured query object (`{filters, relations, scope?}`)", {"dialect": "datalog"})
    rows = [n.model_dump(mode="json") for n in graph.execute_query(ctx.store_path, graph.StructuredQuery(**query))][:limit]
    return {"rows": rows, "scope": scope(len(rows), complete=len(rows) < limit, truncated=len(rows) >= limit)}


def query_execute(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Run a query: `where` over document payloads, `datalog` as a structured graph query, `sparql` rejected for now."""
    require(request, "query")
    dialect, query = request.get("dialect") or "where", request["query"]
    limit = int(request.get("limit") or 200)
    if dialect == "sparql":
        raise rejected("this engine does not serve SPARQL yet; use dialect `where` or `datalog`", {"dialect": dialect})
    if dialect == "where":
        return _where_result(ctx, query, request, limit)
    if dialect == "datalog":
        return _datalog_result(ctx, query, limit)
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
