"""Every edge checked against its relation type, as a report rather than an exception: the
type is a tracked RelationTypeDoc, the target exists, both endpoint classes are allowed (model
names inherit through `base_models`), and cardinality holds.

Each violation is data (`EdgeViolation`: `code` —`types`, `cardinality` or `condition`—, the
edge or node it is about, and the human `message`); `validate_edge_index_by_store` is the same
report as the messages alone, for `check_edges`. Nobody classifies a violation by reading its
message.

In a store that ran `edges init`, an edge sldb derives itself (structural, schema, alias)
whose builtin type the store has not tracked is checked against the definition sldb ships: a
builtin added after that init must not fail every existing store, and a type authored under a
builtin's name does not retype the edges sldb derives. A store that never ran
`edges init` still fails, as before. `untracked_builtins` names those types so
the gap is reported, not hidden; authored edges still need a tracked type. Every edge
condition (its own or its type's) must parse as a predicate of the language (GO08)."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Any

from sldb.store.edge_index.edge_index import EdgeIndex
from sldb.store.edge_index.node_ids import FILE_NODE_TYPE, is_file_node_id
from sldb.store.edge_index.resolve import relation_types_of
from sldb.store.graph.language.predicate_parser import parse_predicate
from sldb.store.model_contract import BUILTIN_RELATION_TYPES, builtin_payload
from sldb.store.models import EdgeNodeRecord, EdgeRecord

_BUILTIN_ORIGINS = ("structural", "schema", "alias")
_SHIPPED = {spec["name"]: builtin_payload(spec) for spec in BUILTIN_RELATION_TYPES}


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


def validate_edge_index_by_store(index: EdgeIndex) -> tuple[list[str], list[str]]:
    """(violations of this store's own edges, those only a linked store's edges commit), as messages."""
    own, linked = validate_edge_index_structured(index)
    return [v.message for v in own], [v.message for v in linked]


def validate_edge_index_structured(index: EdgeIndex) -> tuple[list[EdgeViolation], list[EdgeViolation]]:
    """`validate_edge_index_by_store` as data (`EdgeViolation`), not as text."""
    tracked = relation_types_of(index.nodes)
    effective = _effective_types(tracked)
    own_keys = {_key(e) for e in index.edges if "from_store" not in e.metadata}
    own: list[EdgeViolation] = []
    linked: list[EdgeViolation] = []
    for e in index.edges:
        (own if _key(e) in own_keys else linked).extend(_edge_violations(index.nodes, e, (effective if _derived(e) else tracked).get(e.relation)) + _condition_violations(e))
    cardinality = _cardinality_violations([e for e in index.edges if _derived(e)], effective, own_keys) + _cardinality_violations([e for e in index.edges if not _derived(e)], {**_SHIPPED, **tracked}, own_keys)
    own_final = list(dict.fromkeys(own + [v for v, mine in cardinality if mine]))
    own_messages = {v.message for v in own_final}
    return own_final, list(dict.fromkeys(linked + [v for v, mine in cardinality if not mine and v.message not in own_messages]))


def _key(e: EdgeRecord) -> tuple[str, str, str]:
    return (e.source, e.relation, e.target)


def untracked_builtins(index: EdgeIndex) -> list[str]:
    """Builtin types newer than the store's `edges init` that its derived edges use (re-run init to track them)."""
    tracked = relation_types_of(index.nodes)
    if not _initialised(tracked):
        return []
    return sorted({e.relation for e in index.edges if e.relation not in tracked and e.relation in _SHIPPED and _derived(e)})


def _effective_types(tracked: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """The types a derived edge is checked against once the store ran `edges init`: sldb's own
    definition of a builtin wins, since sldb produces those edges. A store may author a type
    under a builtin's name (selfdoc's code `contains`); it applies to authored edges only."""
    return {**tracked, **_SHIPPED} if _initialised(tracked) else tracked


def _initialised(tracked: dict[str, dict[str, Any]]) -> bool:
    return any(name in _SHIPPED for name in tracked)


def _derived(e: EdgeRecord) -> bool:
    return e.metadata.get("origin") in _BUILTIN_ORIGINS


def _violation(code: str, message: str, e: EdgeRecord) -> EdgeViolation:
    return EdgeViolation(code=code, message=message, source=e.source, relation=e.relation, target=e.target)


def _edge_violations(nodes: dict[str, EdgeNodeRecord], e: EdgeRecord, rt: dict[str, Any] | None) -> list[EdgeViolation]:
    where = f"edge {e.source} -[{e.relation}]-> {e.target}"
    if rt is None:
        hint = " (run `sldb edges init` to track the builtin relation types)" if e.metadata.get("origin") in _BUILTIN_ORIGINS else ""
        return [_violation("types", f"{where}: unknown relation type '{e.relation}'{hint}", e)]
    if not _exists(nodes, e.target) or not _exists(nodes, e.source):
        return [_violation("types", f"{where}: target does not exist", e)]
    ends = (("source", nodes.get(e.source), rt.get("source_types") or []), ("target", nodes.get(e.target), rt.get("target_types") or []))
    return [_violation("types", f"{where}: {end} class '{node.node_type}' not in {end}_types {allowed}", e) for end, node, allowed in ends if node is not None and not _class_ok(nodes, node, allowed)]


def _exists(nodes: dict[str, EdgeNodeRecord], node_id: str) -> bool:
    """Whether an edge end names a node: a `file` end holds by being named, even where no shard
    contributed its node (a simulated batch, an older shard)."""
    return node_id in nodes or is_file_node_id(node_id)


def _condition_violations(e: EdgeRecord) -> list[EdgeViolation]:
    condition = e.metadata.get("condition") or ""
    try:
        _ = parse_predicate(condition) if condition.strip() else None
    except ValueError as exc:
        return [_violation("condition", f"edge {e.source} -[{e.relation}]-> {e.target}: condition does not parse: {exc}", e)]
    return []


def _class_ok(nodes: dict[str, EdgeNodeRecord], node: EdgeNodeRecord, allowed: list[str]) -> bool:
    if node.node_type == FILE_NODE_TYPE:  # a versioned file is not a document class: the type's model lists do not govern it
        return True
    model = nodes.get(f"sldb://model/{node.node_type}")
    if not allowed or ("sldb_document" in allowed and model is not None):
        return True
    lineage = [node.node_type] + list(model.semantics.get("base_models", []) if model else [])
    return any(cls in allowed for cls in lineage)


def _cardinality_violations(edges: list[EdgeRecord], relation_types: dict[str, dict[str, Any]], own_keys: set) -> list[tuple[EdgeViolation, bool]]:
    """(violation, whether an edge of this store is behind it)."""
    unique = {_key(e) for e in edges}  # one fact two stores both emit (a shared model's fields) is one edge
    out_count = Counter((src, rel) for src, rel, _ in unique)
    in_count = Counter((tgt, rel) for _, rel, tgt in unique)
    out_own = {(s_, r) for s_, r, t in unique if (s_, r, t) in own_keys}
    in_own = {(t, r) for s_, r, t in unique if (s_, r, t) in own_keys}
    errors = [(EdgeViolation(code="cardinality", message=f"{src} has {n} '{rel}' targets but cardinality is {_card(relation_types, rel)}", relation=rel, node=src, side="targets"), (src, rel) in out_own) for (src, rel), n in out_count.items() if n > 1 and _card(relation_types, rel) in ("one_to_one", "many_to_one")]
    return errors + [(EdgeViolation(code="cardinality", message=f"{tgt} has {n} '{rel}' sources but cardinality is {_card(relation_types, rel)}", relation=rel, node=tgt, side="sources"), (tgt, rel) in in_own) for (tgt, rel), n in in_count.items() if n > 1 and _card(relation_types, rel) in ("one_to_one", "one_to_many")]


def _card(relation_types: dict[str, dict[str, Any]], relation: str) -> str:
    return relation_types.get(relation, {}).get("cardinality", "many_to_many")
