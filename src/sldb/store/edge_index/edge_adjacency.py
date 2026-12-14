"""The adjacency of an edge list: each node's outgoing and incoming edges, in list order."""

from __future__ import annotations

from sldb.store.models import EdgeRecord

Adjacency = dict[str, list[EdgeRecord]]


def adjacency(edges: list[EdgeRecord]) -> tuple[Adjacency, Adjacency]:
    """(outgoing, incoming) of every node of `edges`, each list in the order of `edges`."""
    out: Adjacency = {}
    into: Adjacency = {}
    for e in edges:
        _add(out, e.source, e)
        _add(into, e.target, e)
    return out, into


def _add(maps: Adjacency, node: str, e: EdgeRecord) -> None:
    """Append `e` to `node`'s list in `maps`, creating the list."""
    found = maps.get(node)
    if found is None:
        maps[node] = [e]
    else:
        found.append(e)
