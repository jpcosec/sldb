"""Write a graph snapshot as portable node-link JSON."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.store.graph.graph_io import save_graph


def save_graph_snapshot(snapshot: Any, path: str | Path | None = None, *, snapshot_path: str | Path | None = None) -> None:
    """Write `snapshot` to `path` (also accepted as `snapshot_path=`) as node-link JSON."""
    target = path if path is not None else snapshot_path
    if target is None:
        raise TypeError("save_graph_snapshot needs a destination path")
    save_graph(snapshot, Path(target))
