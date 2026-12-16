"""The neighbours a section's `edges` entry adds to a row (GD25, q8).

A relation names a relation type (`edge.relation`) or a declaring field (`metadata.field` of a
`references`/`contains` edge), as a path step of the rules language does. The index's
neighbours come first, sorted, then the project graph's (GD21) for the same relation, sorted,
each a document's export id when the index tracks it and a project node id otherwise.
Without `fields` each neighbour is that id; with `fields` each is `{export_id, version, fields}`."""

from __future__ import annotations

from typing import Any, Callable

from sldb.store.edge_index.node_ids import bare, kind
from sldb.views.view_rows import projected, row_of


def row_neighbours(index: Any, graph: Any, row: dict[str, Any], edge: Any, tracked: Callable[[], dict[str, str]], payloads_for: Callable[[list[dict[str, str]]], dict[str, dict[str, Any]]] | None = None, versions: dict[str, str] | None = None) -> list[Any]:
    """The neighbours reached from the row along `edge.relation` in `edge.direction`; `tracked()` is
    `tracked_ids(index)`, read once per view by the caller. With `edge.fields`, each neighbour is
    `{export_id, version, fields}` instead of the id alone (`version` is its document's
    `content_hash`, None when the index does not track it as a local document)."""
    found = index_neighbours(index, row["export_id"], edge.relation, edge.direction)
    for node_id in project_neighbours(graph, row["path"], edge.relation, edge.direction, tracked):
        if node_id not in found:
            found.append(node_id)
    if not getattr(edge, "fields", None):
        return found
    return neighbour_rows(index, found, list(edge.fields), payloads_for, versions or {})


def neighbour_rows(index: Any, export_ids: list[str], fields: list[str], payloads_for: Callable[[list[dict[str, str]]], dict[str, dict[str, Any]]] | None, versions: dict[str, str]) -> list[dict[str, Any]]:
    """`{export_id, version, fields}` per neighbour, in the given order: `fields` from the
    index projection as a row's (`row_of`), a named field the projection lacks read from the
    document itself through `payloads_for`, loaded only for the neighbours that name one."""
    found = [_found(index, export_id) for export_id in export_ids]
    payloads = [projected(index, export_id) for export_id in export_ids]
    complete: dict[str, dict[str, Any]] = {}
    if payloads_for is not None and "*" not in fields:
        needing = [one for one, payload in zip(found, payloads) if one["_tracked"] and any(name not in payload for name in fields)]
        if needing:
            complete = payloads_for(needing)
    neighbours = []
    for one, payload in zip(found, payloads):
        full = row_of(one, fields, payload, complete.get(one["export_id"]), versions.get(one["export_id"]))
        neighbours.append({key: full[key] for key in ("export_id", "version", "fields")})
    return neighbours


def _found(index: Any, export_id: str) -> dict[str, Any]:
    """The row-shaped identity of a neighbour: model, name and path from its index node when
    tracked, parsed from the export id otherwise (a project node id has none)."""
    node = index.node(export_id)
    semantics = node.semantics if node is not None else {}
    parts = export_id.split(":")
    return {"export_id": export_id, "model": semantics.get("model") or (parts[-2] if len(parts) > 1 else ""), "name": semantics.get("name") or parts[-1], "path": semantics.get("path") or "", "_tracked": node is not None}


def index_neighbours(index: Any, export_id: str, relation: str, direction: str) -> list[str]:
    records = index.edges_from(export_id) if direction == "out" else index.edges_to(export_id)
    ends = (bare(r.target if direction == "out" else r.source) for r in records if _is_relation(r, relation))
    return sorted(set(ends))


def _is_relation(record: Any, relation: str) -> bool:
    return record.relation == relation or (record.metadata or {}).get("field") == relation


def project_neighbours(graph: Any, path: str, relation: str, direction: str, tracked: Callable[[], dict[str, str]]) -> list[str]:
    """The project graph's neighbours of the node at `path`, as export ids when tracked."""
    node = graph.nodes.lookup.by_path.get(path) if graph is not None else None
    if node is None:
        return []
    edges = graph.edges_from(node.id) if direction == "out" else graph.edges_to(node.id)
    ends = {e.target_id if direction == "out" else e.source_id for e in edges if e.role == relation}
    if not ends:
        return []
    paths = tracked()
    return sorted({_export_id(graph, paths, end) for end in ends})


def _export_id(graph: Any, tracked: dict[str, str], node_id: str) -> str:
    node = graph.nodes.lookup.by_id.get(node_id)
    return tracked.get(node.path, node_id) if node is not None else node_id


def tracked_ids(index: Any) -> dict[str, str]:
    """`{path: export_id}` of every document of the index."""
    return {n.semantics.get("path"): bare(n.id) for n in index.nodes.values() if kind(n.id) == "document" and n.semantics.get("path")}
