"""Preparation of a written payload for the `on_write` rules: the payload as the
index would compose it (doc-anchor states pinned) and the edges it declares."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.edges.edge_reading import model_type_of
from sldb.store.edge_index.declared_references import declared_reference_edges
from sldb.store.edge_index.doc_anchor_edges import doc_anchor_edges
from sldb.store.edge_index.node_ids import doc_node_id
from sldb.store.edge_index.doc_anchor_states import SUFFIX, field_states, store_current
from sldb.store.model_contract import doc_anchor_fields


def payload_edges(node: str, model_type: type, payload: dict[str, Any]) -> list[Any]:
    """The outgoing edges `payload` declares (`__references__`, `__containment__`, `__doc_anchors__`),
    built as the edge index builds them for a document."""
    model, name = node.rsplit(":", 1)
    return declared_reference_edges(model, name, model_type, payload) + doc_anchor_edges(doc_node_id(node), model_type, payload)


def anchored(store_path: Path, model_type: type, payload: dict[str, Any]) -> dict[str, Any]:
    """`payload` with the state of each of its `__doc_anchors__` fields, as the index adds it."""
    names = [name for name in doc_anchor_fields(model_type) if payload.get(name)]
    if not names:
        return payload
    current = store_current(store_path, model_type_of)
    return {**payload, **{name + SUFFIX: field_states(payload[name], current) for name in names}}
