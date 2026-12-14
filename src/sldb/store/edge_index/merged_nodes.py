"""The winning node of every id, as read and as stamped, and the context nodes in order."""

from __future__ import annotations

from dataclasses import dataclass

from sldb.store.models import EdgeNodeRecord


@dataclass
class Merged:
    """The winning node of every id, as read and as stamped, and the context nodes in order."""

    raw: dict[str, EdgeNodeRecord]
    stamped: dict[str, EdgeNodeRecord]
    special: list[EdgeNodeRecord]


def merge_parts(parts) -> Merged:
    """Every part's raw and stamped nodes merged: the first contributor of an id wins."""
    parts = list(parts)
    raw: dict[str, EdgeNodeRecord] = {}
    stamped: dict[str, EdgeNodeRecord] = {}
    for _, part in parts:
        for read, node in zip(part.raw, part.nodes):
            if read.id not in raw:
                raw[read.id], stamped[read.id] = read, node
    special = [n for _, part in parts for n in part.special if stamped.get(n.id) is n]
    return Merged(raw, stamped, special)
