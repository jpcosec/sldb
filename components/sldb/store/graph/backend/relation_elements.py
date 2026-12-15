"""The elements of the authored edges of an index: an authored edge (`RelationDoc`) is not a
node of the index, but the view gives it an element anyway (`RelationDoc:<name>`, qualified
by its store when linked), whose payload is read from the edge the index holds."""

from __future__ import annotations

from typing import Any

from sldb.store.edge_index.node_ids import RELATION_MODEL, bare
from sldb.store.graph.language.predicate_view import edge


def relations_of(index: Any) -> tuple[dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]], dict[str, list[dict[str, Any]]]]:
    """The authored-edge elements of `index` and the `references` edges their ends declare, both ways:
    out of the element along `source_id` / `target_id`, into an end along the field that names it
    (so `^source_id` reaches the edge from its source)."""
    relations: dict[str, dict[str, Any]] = {}
    rel_out: dict[str, list[dict[str, Any]]] = {}
    rel_in: dict[str, list[dict[str, Any]]] = {}
    for record in getattr(index, "edges", None) or ():
        _add_relation(relations, rel_out, rel_in, record)
    return relations, rel_out, rel_in


def _add_relation(relations: dict, rel_out: dict, rel_in: dict, record: Any) -> None:
    """One authored edge's element and its `references` edges, when it declares one not yet seen."""
    export_id, payload = _relation_of(record)
    if export_id is None or export_id in relations:
        return
    relations[export_id] = payload
    for field in ("source_id", "target_id"):
        end = payload[field]
        rel_out.setdefault(export_id, []).append(edge(export_id, "references", end, field, end))
        rel_in.setdefault(end, []).append(edge(export_id, "references", end, field, end))


def _relation_of(record: Any) -> tuple[str | None, dict[str, Any]]:
    """`(export id, payload)` of the authored edge `record` declares; (None, {}) for any other edge
    (the reverse of an undirected type included: it declares no element of its own)."""
    meta = record.metadata or {}
    name = meta.get("relation_doc")
    if meta.get("origin") != "relation_doc" or not name or meta.get("reverse"):
        return None, {}
    store = meta.get("from_store")
    export_id = f"{store}:{RELATION_MODEL}:{name}" if store else f"{RELATION_MODEL}:{name}"
    return export_id, _relation_payload(record, meta, name)


def _relation_payload(record: Any, meta: dict, name: str) -> dict[str, Any]:
    """The payload of the element `record` declares: its ends, type, condition and attributes."""
    attributes = meta.get("attributes") or {}
    return {
        "title": meta.get("title") or name,
        "source_id": bare(record.source),
        "target_id": bare(record.target),
        "relation_type": record.relation,
        "condition": meta.get("condition") or "",
        "notes": meta.get("notes") or "",
        "attributes": dict(attributes) if isinstance(attributes, dict) else attributes,
    }
