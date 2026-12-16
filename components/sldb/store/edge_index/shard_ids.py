"""A shard written under an older EDGE_INDEX_VERSION still names its nodes the old way
(`sldb://<kind>/...`, before AD04). Until it is rebuilt it is read with its ids rewritten to
canonical addresses, so a composed index never mixes the two forms: the case of a linked
store nobody has rebuilt yet."""

from __future__ import annotations

from typing import TypeVar

from sldb.store.edge_index.node_id_legacy import canonical_node_id
from sldb.store.edge_index.node_ids import EDGE_INDEX_VERSION
from sldb.store.models import EdgeContribution

Part = TypeVar("Part", bound=EdgeContribution)


def with_current_ids(part: Part) -> Part:
    """`part` as built, when its ids are already canonical; else a copy with every node id and
    edge end rewritten (the cached instance is never edited)."""
    if part.edges_version.split("|", 1)[0] == EDGE_INDEX_VERSION or not _has_old_ids(part):
        return part
    nodes = [n.model_copy(update={"id": canonical_node_id(n.id)}) for n in part.nodes]
    edges = [e.model_copy(update={"source": canonical_node_id(e.source), "target": canonical_node_id(e.target)}) for e in part.edges]
    return part.model_copy(update={"nodes": nodes, "edges": edges})


def _has_old_ids(part: EdgeContribution) -> bool:
    return any(n.id.startswith("sldb://") for n in part.nodes) or any(e.source.startswith("sldb://") or e.target.startswith("sldb://") for e in part.edges)
