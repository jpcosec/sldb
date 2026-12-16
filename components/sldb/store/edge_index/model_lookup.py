"""The model node a store sees under a name (AD05): its own model, or the one it inherits,
named by the owner store. The store's `has_model` edges say which; a name the store does
not register falls back to its own address."""

from __future__ import annotations

from typing import Any

from sldb.store.edge_index.node_id_parts import model_of, store_of
from sldb.store.edge_index.node_ids import STORE_NODE_ID, model_node_id


def model_node_seen(index: Any, name: str, store: str | None = None) -> str:
    """The id of model `name` as `store` (None: the local store) sees it."""
    prefix = f"{store}:" if store else ""
    for e in index.edges_from(prefix + STORE_NODE_ID, "has_model"):
        if model_of(e.target) == name:
            return e.target
    return prefix + model_node_id(name)


def model_record(index: Any, name: str | None, store: str | None = None) -> Any:
    """The model node `name` as `store` sees it, or None."""
    return index.node(model_node_seen(index, name, store)) if name and index is not None else None


def document_model(index: Any, node: Any) -> Any:
    """The model node of a document node, as the document's store sees it."""
    return model_record(index, node.node_type, store_of(node.id))
