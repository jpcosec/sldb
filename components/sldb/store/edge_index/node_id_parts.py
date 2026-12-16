"""The parts of a node id a caller asks for: whether it is a document, its export id, the
store it is qualified with, its model. Canonical and old ids alike."""

from __future__ import annotations

from sldb.store.edge_index.node_id_reading import _OLD, _local, bare, kind


def is_document(node_id: str) -> bool:
    """Whether `node_id` (canonical or old) is a document's node."""
    return kind(node_id) == "document"


def export_of(node_id: str) -> str:
    """The export id (`Model:name`, `store:Model:name` if linked) of a document's or a
    section's node; any other id in its bare form."""
    return bare(node_id).split("#", 1)[0]


def store_of(node_id: str) -> str | None:
    """The link name a node id is qualified with, or None for the local store's."""
    local = _local(node_id[len(_OLD):] if node_id.startswith(_OLD) else node_id)
    if node_id.startswith(_OLD):
        parts = export_of(node_id).split(":")
        return parts[0] if kind(node_id) in ("document", "section") and len(parts) == 3 else None
    return node_id[: len(node_id) - len(local) - 1] if local != node_id else None


def model_of(node_id: str) -> str | None:
    """The model of a document, section, field or model node; None for any other."""
    found = kind(node_id)
    if found == "model":
        return bare(node_id)
    if found in ("document", "section", "field"):
        short = bare(node_id).split("#", 1)[0]
        return short.split(".", 1)[0] if found == "field" else short.split(":")[-2]
    return None
