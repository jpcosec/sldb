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

from sldb.store.edge_index.node_ids import RELATION_MODEL, bare, kind
from sldb.store.graph.backend.index_semantics import index_semantics
from sldb.store.graph.backend.relation_elements import relations_of
from sldb.store.graph.language.predicate_view import edge, node
from sldb.store.edge_index.model_lookup import model_record


def index_view(index: Any, projection: dict[str, dict[str, Any] | None] | None = None) -> dict[str, Any]:
    """The view of `index` (None reads as an empty index)."""
    docs, semantics, own, relations, rel_out, rel_in = _of_index(index)
    payloads = projection if projection is not None else own
    families: dict[str, list[str]] = {}  # per model, not per node: a desk has thousands of nodes and dozens of models
    of = lambda m: families[m] if m in families else families.setdefault(m, family(index, m))  # noqa: E731
    read = lambda i: _node(docs, payloads, relations, i, of)  # noqa: E731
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
        relations, rel_out, rel_in = relations_of(index)
        _LAST[:] = [index, (docs, index_semantics(index), {i: n.payload for i, n in docs.items()}, relations, rel_out, rel_in)]
    return _LAST[1]


def _node(docs: dict, payloads: dict, relations: dict, export_id: str, family_of: Any) -> dict[str, Any] | None:
    if export_id not in docs and export_id not in payloads and export_id not in relations:
        return None
    model, payload = _model_payload(docs, payloads, relations, export_id)
    return node(export_id, model, dict(payload or {}), list(family_of(model)))


def _model_payload(docs: dict, payloads: dict, relations: dict, export_id: str) -> tuple[str, Any]:
    """`(model, payload)` of an element: its document record's, the authored element's, or the
    projection's alone (a payload with no node of its own)."""
    record = docs.get(export_id)
    if record is not None:
        return record.node_type, payloads.get(export_id) if export_id in payloads else record.payload
    if export_id in relations:
        return RELATION_MODEL, payloads.get(export_id) if payloads.get(export_id) is not None else relations[export_id]
    return export_id.rsplit(":", 1)[0].rsplit(":", 1)[-1], payloads.get(export_id)


def family(index: Any, model: str) -> list[str]:
    """Every base model of `model`, transitively, as the index's model nodes declare them."""
    found: list[str] = []
    pending = [model]
    while pending and index is not None:
        record = model_record(index, pending.pop())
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
