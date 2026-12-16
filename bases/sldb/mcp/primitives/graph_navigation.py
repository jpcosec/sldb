"""`navigate`: walk the edge index breadth-first and never answer a silent empty."""

from __future__ import annotations

from typing import Any
import sldb.api as api

from ..addresses import node_or_document
from .envelope import missing, require, scope
from sldb.store.edge_index.node_id_parts import export_of, is_document


def _payload_of(ctx: Any, address: str) -> dict[str, Any]:
    if is_document(address):
        ref = export_of(address)
        return dict(api.runtime_document(ctx.store_path, None, ref.replace(":", "/", 1)).payload)
    return {}


def _matches(ctx: Any, address: str, where: str) -> bool:
    if not where:
        return True
    try:
        return api.where_matches(where, _payload_of(ctx, address))
    except Exception:
        return False


def _step(ctx: Any, frontier: list[str], follow: set[str], where: str, seen: set[str], edges: list[dict[str, Any]]) -> list[str]:
    nxt: list[str] = []
    for address in frontier:
        for edge in api.edges_from(ctx.store_path, address, None):
            if follow and edge.relation not in follow:
                continue
            edges.append(edge.model_dump(mode="json"))
            if edge.target not in seen and _matches(ctx, edge.target, where):
                seen.add(edge.target)
                nxt.append(edge.target)
    return nxt


def _walk(ctx: Any, start: str, follow: set[str], depth: int, where: str, limit: int) -> dict[str, Any]:
    seen, frontier, edges = {start}, [start], []
    for _ in range(depth):
        frontier = _step(ctx, frontier, follow, where, seen, edges)
        if len(seen) > limit:
            return {"nodes": sorted(seen)[:limit], "edges": edges[:limit], "scope": scope(len(seen), complete=False, truncated=True)}
        if not frontier:
            break
    return {"nodes": sorted(seen), "edges": edges, "scope": scope(len(seen))}


def navigate(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Walk from a node following relations up to `depth`, breadth-first, optionally filtered by `where`."""
    require(request, "from")
    start = node_or_document(str(request["from"]))
    if api.edge_node(ctx.store_path, start) is None:
        raise missing(f"the edge index has no node {start}", {"from": request["from"]})
    return _walk(ctx, start, set(request.get("follow") or []), int(request.get("depth") or 1), request.get("where") or "", int(request.get("limit") or 200))
