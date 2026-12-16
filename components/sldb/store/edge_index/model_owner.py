"""A model is named by the store that defines it (AD05).

A store that inherits a model from a linked store (`origin` of its model entry) contributes it
under the owner's name: `<origin>:st/Model`, `<origin>:st/Model/@field`. Two classes with the
same name in two stores are then two nodes, and their fields never mix."""

from __future__ import annotations

from pathlib import Path

from sldb.store.edge_index.node_id_parts import model_of, store_of
from sldb.store.edge_index.node_id_reading import kind

_MODEL_KINDS = ("model", "field")


def origins_of(store_path: Path) -> dict[str, str]:
    """`{model: owner store name}` of the models the store inherits."""
    from sldb.store.io import load_store_index

    return {m.name: m.origin for m in load_store_index(store_path, copy=False).models if m.origin}


def owner_qualified(node_id: str, origins: dict[str, str] | None) -> str:
    """The id of an inherited model or of one of its fields, named by its owner store; any
    other id, unchanged."""
    if not origins or kind(node_id) not in _MODEL_KINDS or store_of(node_id) is not None:
        return node_id
    owner = origins.get(model_of(node_id) or "")
    return f"{owner}:{node_id}" if owner else node_id
