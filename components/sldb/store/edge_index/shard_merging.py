"""Merging one store's contributions into the composed index's nodes and edges.

The same node id is one node, the first contributor's; every node is stamped with the
`source` facet of the store it came from. `compose._compose` merges every store this way.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from sldb.store.edge_index.shard_reading import read_store_contributions
from sldb.store.models import EdgeContribution, EdgeNodeRecord, EdgeRecord, ModelEdges
from sldb.store.edge_index.model_owner import origins_of


def merge_store_contributions(path: Path, name: str | None, exclude_tags: frozenset[str], nodes: dict, edges: list[EdgeRecord], fields: dict[str, list[str]], qualify) -> list[str]:
    """One store's parts merged into `nodes`/`edges` (first contributor wins) and its
    projected fields into `fields`; the store's stale export ids, qualified by `name`
    (`qualify`, handed in: `federation` is an outer axis, as in `store_layer`)."""
    parts, stale_here = read_store_contributions(path, exclude_tags)
    for part in parts:
        if isinstance(part, ModelEdges):
            fields.setdefault(part.model_name, part.projected_fields)
    origins = origins_of(path)
    _merge((qualify(p, name, origins) for p in parts), nodes, edges, _source(path))
    return [f"{name}:{export_id}" if name else export_id for export_id in stale_here]


def _merge(parts: Iterable[EdgeContribution], nodes: dict[str, EdgeNodeRecord], edges: list[EdgeRecord], source: dict) -> None:
    for part in parts:
        edges += part.edges
        for node in part.nodes:
            nodes.setdefault(node.id, _stamped(node, source))


def _stamped(node: EdgeNodeRecord, source: dict) -> EdgeNodeRecord:
    return node.model_copy(update={"facets": {**node.facets, "source": source}})


def _source(store_path: Path) -> dict:
    return {"generated_from": "sldb.store.edge_index", "store_path": str(store_path)}
