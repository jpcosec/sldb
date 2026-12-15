"""One contribution's edges after the rules, with what the rules read to get them."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sldb.store.models import EdgeRecord


@dataclass(frozen=True)
class Finalized:
    """One contribution's edges after the rules, with what the rules read to get them."""

    edges: list[EdgeRecord]
    kept: list[EdgeRecord]
    problems: list[str]
    unresolved: list[Any]
    ids: frozenset[str]
    paths: frozenset[str]
    out: dict[str, list[EdgeRecord]]
    into: dict[str, list[EdgeRecord]]
