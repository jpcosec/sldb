"""The language's graph view (p8) over a composed edge index and its payload projection.

Document nodes are named by export id (`Model:name`). A node's payload is its projection
entry (`load(index, projection)`), else the projection its shard carries (GO04); its family is
its model and every base the model nodes name (`base_models`, transitively). The domain of a
subject-less `eval` is the projection's documents, or every document node when no projection
was loaded (h1).

An authored edge (a `RelationDoc`) is not a node of the index: the index holds it as an edge
whose metadata names the document (`relation_doc`), its condition and its `attributes`. The
view gives it an element anyway, `RelationDoc:<name>` (qualified by its store when linked),
whose payload is read from that edge, so a predicate can take it as subject (`model <=
RelationDoc`), read its `attributes` and reach its ends along `source_id` / `target_id`. The
reverse an undirected type gains at composition (`metadata.reverse`) is the same edge, not a
second element. Ordinary documents keep their domain: the element's model is `RelationDoc`,
so only a predicate that asks for that family (or for no family) ever meets it.
"""

from __future__ import annotations

from typing import Any

from sldb.store.edge_index.node_ids import RELATION_MODEL, bare, kind, model_node_id
from sldb.store.graph.backend.index_semantics import index_semantics
from sldb.store.graph.language.predicate_view import edge, node


def index_view(index: Any, projection: dict[str, dict[str, Any] | None] | None = None) -> dict[str, Any]:
    """The view of `index` (None reads as an empty index)."""
    docs, semantics, own, relations, rel_out, rel_in = _of_index(index)
    payloads = projection if projection is not None else own
    read = lambda i: _node(index, docs, payloads, relations, i)  # noqa: E731
    out = lambda i: _edges(index, i, "edges_from", rel_out.get(i, ()) if i in relations else ())  # noqa: E731
    into = lambda i: _edges(index, i, "edges_to", rel_in.get(i, ()))  # noqa: E731
    return {"node": read, "out": out, "in": into, "ids": lambda: sorted(set(payloads) | set(relations)), **semantics}


_LAST: list[Any] = [None, None]  # [index, (docs, semantics, payloads, relations, rel_out, rel_in)]: a board evaluates one index once per task


def authored_relations(index: Any) -> dict[str, dict[str, Any]]:
    """The element of every authored edge of `index`, by export id: its `RelationDoc` payload read
    from the edge the index holds (endpoints, relation type, effective condition, `attributes`)."""
    return dict(_of_index(index)[3])


def _of_index(index: Any) -> tuple[dict, dict, dict, dict, dict, dict]:
    """The document nodes, semantics, own payloads and authored-edge elements of `index`, kept for
    the last index seen: composed indexes are cached objects that a write replaces, so identity is
    the key."""
    if index is None or _LAST[0] is not index:
        docs = {bare(n.id): n for n in (index.nodes.values() if index is not None else ()) if kind(n.id) == "document"}
        relations, rel_out, rel_in = _relations_of(index)
        _LAST[:] = [index, (docs, index_semantics(index), {i: n.payload for i, n in docs.items()}, relations, rel_out, rel_in)]
    return _LAST[1]


def _relations_of(index: Any) -> tuple[dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]], dict[str, list[dict[str, Any]]]]:
    """The authored-edge elements of `index` and the `references` edges their ends declare, both ways:
    out of the element along `source_id` / `target_id`, into an end along the field that names it
    (so `^source_id` reaches the edge from its source)."""
    relations: dict[str, dict[str, Any]] = {}
    rel_out: dict[str, list[dict[str, Any]]] = {}
    rel_in: dict[str, list[dict[str, Any]]] = {}
    for record in getattr(index, "edges", None) or ():
        export_id, payload = _relation_of(record)
        if export_id is None or export_id in relations:
            continue
        relations[export_id] = payload
        for field in ("source_id", "target_id"):
            end = payload[field]
            rel_out.setdefault(export_id, []).append(edge(export_id, "references", end, field, end))
            rel_in.setdefault(end, []).append(edge(export_id, "references", end, field, end))
    return relations, rel_out, rel_in


def _relation_of(record: Any) -> tuple[str | None, dict[str, Any]]:
    """`(export id, payload)` of the authored edge `record` declares; (None, {}) for any other edge
    (the reverse of an undirected type included: it declares no element of its own)."""
    meta = record.metadata or {}
    name = meta.get("relation_doc")
    if meta.get("origin") != "relation_doc" or not name or meta.get("reverse"):
        return None, {}
    store = meta.get("from_store")
    attributes = meta.get("attributes") or {}
    payload = {
        "title": meta.get("title") or name,
        "source_id": bare(record.source),
        "target_id": bare(record.target),
        "relation_type": record.relation,
        "condition": meta.get("condition") or "",
        "notes": meta.get("notes") or "",
        "attributes": dict(attributes) if isinstance(attributes, dict) else attributes,
    }
    return f"{store}:{RELATION_MODEL}:{name}" if store else f"{RELATION_MODEL}:{name}", payload


def _node(index: Any, docs: dict, payloads: dict, relations: dict, export_id: str) -> dict[str, Any] | None:
    if export_id not in docs and export_id not in payloads and export_id not in relations:
        return None
    record = docs.get(export_id)
    if record is not None:
        model = record.node_type
        payload = payloads.get(export_id) if export_id in payloads else record.payload
    elif export_id in relations:
        model = RELATION_MODEL
        payload = payloads.get(export_id) if export_id in payloads and payloads.get(export_id) is not None else relations[export_id]
    else:
        model = export_id.rsplit(":", 1)[0].rsplit(":", 1)[-1]
        payload = payloads.get(export_id)
    return node(export_id, model, dict(payload or {}), family(index, model))


def family(index: Any, model: str) -> list[str]:
    """Every base model of `model`, transitively, as the index's model nodes declare them."""
    found: list[str] = []
    pending = [model]
    while pending and index is not None:
        record = index.node(model_node_id(pending.pop()))
        bases = (record.semantics.get("base_models") or []) if record is not None else []
        new = [b for b in bases if b not in found and b != model]
        found += new
        pending += new
    return found


def _edges(index: Any, export_id: str, direction: str, extra: Any = ()) -> list[dict[str, Any]]:
    if index is None:
        return []
    return [_edge(e) for e in getattr(index, direction)(export_id)] + list(extra)


def _edge(record: Any) -> dict[str, Any]:
    meta = record.metadata
    return edge(bare(record.source), record.relation, bare(record.target), meta.get("field"), meta.get("declared"))
