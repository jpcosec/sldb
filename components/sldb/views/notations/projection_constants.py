"""Constants and ids of projection views."""

from __future__ import annotations

from pathlib import Path
from sldb.store.edge_index.node_ids import doc_node_id

VIEW_MODEL = "ViewDoc"
DIRECTIONS = ("both", "outgoing", "incoming")
VIEWS_DIR = Path("sldb") / "views"


def node_id(model: str, name: str) -> str:
    """The edge-index id of a document: ``st/<Model>/<name>``."""
    return doc_node_id(f"{model}:{name}")
