"""One edge-index violation as data (validation's report, never an exception)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EdgeViolation:
    """One edge-index violation as data: its `code` (`types`, `cardinality` or `condition`),
    the `message` `check_edges` shows, and what it is about — the edge (`source`, `relation`,
    `target` node ids) or, for a cardinality violation, the `node` with too many on `side`
    (`targets` or `sources`) of `relation`."""

    code: str
    message: str
    source: str = ""
    relation: str = ""
    target: str = ""
    node: str = ""
    side: str = ""
