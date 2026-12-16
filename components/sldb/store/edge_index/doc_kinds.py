"""The three kinds of document that are not nodes themselves: a RelationTypeDoc becomes a
`relation_type` node, an anchor document an `anchor` node, a RelationDoc one authored edge."""

from __future__ import annotations

from typing import Any, Callable

from sldb.store.edge_index.anchor_targets import anchor_targets
from sldb.store.edge_index.node_ids import ANCHOR_TAG, FILE_NODE_TYPE, RELATION_MODEL, RELATION_TYPE_MODEL, anchor_node_id, file_node_id, file_path, model_node_id, relation_type_node_id
from sldb.store.edge_index.records import edge
from sldb.store.models import DocumentEntry, EdgeContribution, EdgeNodeRecord, EdgeRecord
from sldb.store.edge_index.relation_end import relation_end

Payload = dict[str, Any]


def special_contribution(model_name: str, doc: DocumentEntry, payload_of: Callable[[], Payload | None]) -> EdgeContribution | None:
    """The contribution of a relation type, relation or anchor document; None for a plain one
    (or one whose payload cannot be read: it stays a plain document)."""
    builder = _builder_for(model_name, doc)
    payload = payload_of() if builder is not None else None
    if builder is None or payload is None:
        return None
    return builder(doc, payload)


def _builder_for(model_name: str, doc: DocumentEntry) -> Callable[[DocumentEntry, Payload], EdgeContribution | None] | None:
    if model_name == RELATION_TYPE_MODEL:
        return _relation_type
    if model_name == RELATION_MODEL:
        return _relation
    return _anchor if ANCHOR_TAG in doc.semantic_tags else None


def _relation_type(doc: DocumentEntry, p: Payload) -> EdgeContribution:
    return relation_type_contribution(doc.name, p)


def relation_type_contribution(doc_name: str, p: Payload) -> EdgeContribution:
    """The `relation_type` node a RelationTypeDoc payload declares, and its schema edges."""
    rid = relation_type_node_id(p["name"])
    node = EdgeNodeRecord(id=rid, node_type="relation_type", semantics={**p, "doc": doc_name})
    edges = [edge(rid, model_node_id(cls), kind, "schema") for kind, key in (("applies_to_source", "source_types"), ("applies_to_target", "target_types")) for cls in p.get(key, [])]
    return EdgeContribution(nodes=[node], edges=edges)


def _relation(doc: DocumentEntry, p: Payload) -> EdgeContribution:
    """The authored edge, with its own condition; the type's condition, axis and direction are
    another document's and are applied when the index is composed. A `file:<path>` end is not a
    document: the relation's shard contributes its `file` node, so the end exists wherever the
    edge does (the same reason tag nodes are contributed by whoever tags)."""
    return EdgeContribution(nodes=relation_file_nodes(p), edges=[relation_edge(doc.name, p)])


def relation_file_nodes(p: Payload) -> list[EdgeNodeRecord]:
    """The `file` nodes a RelationDoc payload's `file:<path>` ends name, one per distinct path."""
    paths = {path for end in ("source_id", "target_id") if (path := file_path(str(p.get(end) or ""))) is not None}
    return [EdgeNodeRecord(id=file_node_id(path), node_type=FILE_NODE_TYPE, semantics={"path": path}) for path in sorted(paths)]


def relation_edge(doc_name: str, p: Payload) -> EdgeRecord:
    """The authored edge a RelationDoc's payload declares, before the index is composed."""
    metadata = {"relation_doc": doc_name, "condition": p.get("condition") or "", "axis": ""}
    if p.get("attributes"):
        metadata["attributes"] = dict(p["attributes"])  # an edge without them keeps its old shard
    (source, source_path), (target, target_path) = relation_end(str(p["source_id"])), relation_end(str(p["target_id"]))
    metadata.update({key: path for key, path in (("source_path", source_path), ("target_path", target_path)) if path})
    return edge(source, target, p["relation_type"], "relation_doc", **metadata)


def _anchor(doc: DocumentEntry, p: Payload) -> EdgeContribution | None:
    if "symbol" not in p or "ref" not in p:
        return None
    aid = anchor_node_id(str(p["symbol"]))
    node = EdgeNodeRecord(id=aid, node_type="anchor", semantics={**p, "doc": doc.name})
    return EdgeContribution(nodes=[node], edges=[edge(aid, target, "names", "alias") for target in anchor_targets(p)])
