"""`SpecHeader`: the component spec's id, title and named source."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SpecHeader:
    """The spec's id and title, and the source named in its description."""

    spec_id: str = "sldb-graph"
    title: str = "sldb graph"
    source: str = "graph"
