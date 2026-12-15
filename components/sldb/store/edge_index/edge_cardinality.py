"""Cardinality (one_to_one, many_to_one, one_to_many) checked over an edge list."""

from __future__ import annotations

from collections import Counter
from typing import Any

from sldb.store.edge_index.edge_violation import EdgeViolation
from sldb.store.models import EdgeRecord


def cardinality_violations(edges: list[EdgeRecord], relation_types: dict[str, dict[str, Any]], own_keys: set) -> list[tuple[EdgeViolation, bool]]:
    """(violation, whether an edge of this store is behind it), over the unique edges."""
    unique = {_key(e) for e in edges}  # one fact two stores both emit (a shared model's fields) is one edge
    out_count = Counter((src, rel) for src, rel, _ in unique)
    in_count = Counter((tgt, rel) for _, rel, tgt in unique)
    return _out_violations(out_count, unique, relation_types, own_keys) + _in_violations(in_count, unique, relation_types, own_keys)


def _key(e: EdgeRecord) -> tuple[str, str, str]:
    return (e.source, e.relation, e.target)


def _out_violations(counts: Counter, unique: set, relation_types: dict, own_keys: set) -> list[tuple[EdgeViolation, bool]]:
    """Nodes with too many outgoing edges of a one-valued relation."""
    own = {(s_, r) for s_, r, t in unique if (s_, r, t) in own_keys}
    return [(EdgeViolation(code="cardinality", message=f"{src} has {n} '{rel}' targets but cardinality is {_card(relation_types, rel)}", relation=rel, node=src, side="targets"), (src, rel) in own) for (src, rel), n in counts.items() if n > 1 and _card(relation_types, rel) in ("one_to_one", "many_to_one")]


def _in_violations(counts: Counter, unique: set, relation_types: dict, own_keys: set) -> list[tuple[EdgeViolation, bool]]:
    """Nodes with too many incoming edges of a one-valued relation."""
    own = {(t, r) for s_, r, t in unique if (s_, r, t) in own_keys}
    return [(EdgeViolation(code="cardinality", message=f"{tgt} has {n} '{rel}' sources but cardinality is {_card(relation_types, rel)}", relation=rel, node=tgt, side="sources"), (tgt, rel) in own) for (tgt, rel), n in counts.items() if n > 1 and _card(relation_types, rel) in ("one_to_one", "one_to_many")]


def _card(relation_types: dict[str, dict[str, Any]], relation: str) -> str:
    return relation_types.get(relation, {}).get("cardinality", "many_to_many")
