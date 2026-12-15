"""Write a graph snapshot as portable node-link JSON."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sldb.store.graph.graph_io import graph_snapshot_networkx


def save_graph_snapshot(snapshot: Any, path: str | Path | None = None, *, snapshot_path: str | Path | None = None) -> None:
    """Write `snapshot` to `path` (also accepted as `snapshot_path=`) as node-link JSON."""
    target = path if path is not None else snapshot_path
    if target is None:
        raise TypeError("save_graph_snapshot needs a destination path")
    destination = Path(target)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(graph_snapshot_networkx(snapshot), indent=2, ensure_ascii=False), encoding="utf-8")
