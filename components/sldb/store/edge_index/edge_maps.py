"""The adjacency of a kept composition (`layered_compose`): each node's outgoing and incoming
edges, in the order of the composed edge list, brought current per contribution. A
contribution finalized again moves only the lists of the nodes its old or new edges touch;
those are rebuilt by joining, in contribution order, the slices of the contributions that hold
the node. Lists and dicts are never changed in place, so an index handed out before keeps its own."""

from __future__ import annotations

from itertools import chain
from typing import Any

from sldb.store.edge_index.edge_adjacency import Adjacency, adjacency  # noqa: F401 - adjacency re-exported

class EdgeMaps:
    """`out` and `into` over finalized contributions (`layered_compose.Finalized`, whose `out`
    and `into` are their own slices), with which contributions hold each node."""

    def __init__(self) -> None:
        self.out: Adjacency = {}
        self.into: Adjacency = {}
        self.finals: dict[tuple, Any] = {}
        self.holders: tuple[dict[str, set], dict[str, set]] = ({}, {})

    def update(self, finals: dict[tuple, Any]) -> tuple[Adjacency, Adjacency]:
        """The maps over `finals` (in contribution order); only the nodes of the contributions
        that are new, gone or another object than last time are joined again."""
        moved = [key for key in finals.keys() | self.finals.keys() if finals.get(key) is not self.finals.get(key)]
        if len(moved) * 2 > len(finals):
            return self._rebuilt(finals)
        position = {key: i for i, key in enumerate(finals)}
        self.out = self._joined(self.out, self.holders[0], moved, finals, position, "out")
        self.into = self._joined(self.into, self.holders[1], moved, finals, position, "into")
        self.finals = finals
        return self.out, self.into

    def _rebuilt(self, finals: dict[tuple, Any]) -> tuple[Adjacency, Adjacency]:
        self.out, self.into = adjacency(list(chain.from_iterable(f.kept for f in finals.values())))
        self.holders = ({}, {})
        for key, f in finals.items():
            for node in f.out:
                self.holders[0].setdefault(node, set()).add(key)
            for node in f.into:
                self.holders[1].setdefault(node, set()).add(key)
        self.finals = finals
        return self.out, self.into

    def _joined(self, maps: Adjacency, holders: dict[str, set], moved: list[tuple], finals: dict[tuple, Any], position: dict[tuple, int], side: str) -> Adjacency:
        maps, touched = dict(maps), set()
        for key in moved:
            _touch_key(key, self.finals.get(key), finals.get(key), holders, touched, side)
        for node in touched:
            _place_node(maps, holders, node, finals, position, side)
        return maps


def _touch_key(key: tuple, before: Any, after: Any, holders: dict[str, set], touched: set, side: str) -> None:
    """Every node `key`'s old or new contribution holds on `side`, marking and (un)holding it."""
    for f, add in ((before, False), (after, True)):
        for node in (getattr(f, side) if f is not None else ()):
            touched.add(node)
            (holders.setdefault(node, set()).add if add else holders.get(node, set()).discard)(key)


def _place_node(maps: Adjacency, holders: dict[str, set], node: str, finals: dict[tuple, Any], position: dict[tuple, int], side: str) -> None:
    """`node`'s joined list in `maps` (in contribution order), or its removal when none hold it."""
    keys = sorted((k for k in holders.get(node, ()) if k in finals), key=position.__getitem__)
    joined = list(chain.from_iterable(getattr(finals[k], side)[node] for k in keys))
    if joined:
        maps[node] = joined
    else:
        maps.pop(node, None)
        holders.pop(node, None)
