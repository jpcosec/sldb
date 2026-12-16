"""Every edge checked against its relation type, as a report rather than an exception: the
type is a tracked RelationTypeDoc, the target exists, both endpoint classes are allowed (model
names inherit through `base_models`), and cardinality holds.

Each violation is data (`EdgeViolation`: `code` —`types`, `cardinality` or `condition`—, the
edge or node it is about, and the human `message`); `validate_edge_index_by_store` is the same
report as the messages alone, for `check_edges`.

In a store that ran `edges init`, a derived edge (structural, schema, alias) whose builtin
type is not tracked is checked against the definition sldb ships (a builtin added after that
init must not fail every existing store); `untracked_builtins` names those types. A store that
never ran `edges init` still fails, as before. Every edge condition must parse (GO08)."""

from __future__ import annotations

from typing import Any

from sldb.store.edge_index.edge_cardinality import cardinality_violations
from sldb.store.edge_index.edge_index import EdgeIndex
from sldb.store.edge_index.edge_violation import EdgeViolation  # noqa: F401 - re-exported
from sldb.store.edge_index.node_ids import FILE_NODE_TYPE, is_file_node_id
from sldb.store.edge_index.resolve import relation_types_of
from sldb.store.graph.language.predicate_parser import parse_predicate
from sldb.store.model_contract import BUILTIN_RELATION_TYPES, builtin_payload
from sldb.store.models import EdgeNodeRecord, EdgeRecord
from sldb.store.edge_index.edge_path_check import missing_paths
from sldb.store.edge_index.model_lookup import document_model

_BUILTIN_ORIGINS = ("structural", "schema", "alias", "text")
_SHIPPED = {spec["name"]: builtin_payload(spec) for spec in BUILTIN_RELATION_TYPES}


def validate_edge_index_by_store(index: EdgeIndex) -> tuple[list[str], list[str]]:
    """(violations of this store's own edges, those only a linked store's edges commit), as messages."""
    own, linked = validate_edge_index_structured(index)
    return [v.message for v in own], [v.message for v in linked]


def validate_edge_index_structured(index: EdgeIndex) -> tuple[list[EdgeViolation], list[EdgeViolation]]:
    """`validate_edge_index_by_store` as data (`EdgeViolation`), not as text."""
    tracked = relation_types_of(index.nodes)
    effective = _effective_types(tracked)
    own_keys = {_key(e) for e in index.edges if "from_store" not in e.metadata}
    own, linked, cardinality = _all_violations(index, tracked, effective, own_keys)
    own_final = list(dict.fromkeys(own + [v for v, mine in cardinality if mine]))
    own_messages = {v.message for v in own_final}
    return own_final, list(dict.fromkeys(linked + [v for v, mine in cardinality if not mine and v.message not in own_messages]))



def _all_violations(index: EdgeIndex, tracked: dict, effective: dict, own_keys: set) -> tuple[list[EdgeViolation], list[EdgeViolation], list]:
    """Every edge's violations (own and linked) and the cardinality ones, as `(own, linked, cardinality)`."""
    own: list[EdgeViolation] = []
    linked: list[EdgeViolation] = []
    for e in index.edges:
        (own if _key(e) in own_keys else linked).extend(_edge_violations(index, e, (effective if _derived(e) else tracked).get(e.relation)) + _condition_violations(e) + [_violation("path", m, e) for m in missing_paths(index.nodes, e)])
    cardinality = cardinality_violations([e for e in index.edges if _derived(e)], effective, own_keys) + cardinality_violations([e for e in index.edges if not _derived(e)], {**_SHIPPED, **tracked}, own_keys)
    return own, linked, cardinality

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


def _edge_violations(index: EdgeIndex, e: EdgeRecord, rt: dict[str, Any] | None) -> list[EdgeViolation]:
    where = f"edge {e.source} -[{e.relation}]-> {e.target}"
    if rt is None:
        hint = " (run `sldb edges init` to track the builtin relation types)" if e.metadata.get("origin") in _BUILTIN_ORIGINS else ""
        return [_violation("types", f"{where}: unknown relation type '{e.relation}'{hint}", e)]
    if not _exists(index.nodes, e.target) or not _exists(index.nodes, e.source):
        return [_violation("types", f"{where}: target does not exist", e)]
    ends = (("source", index.nodes.get(e.source), rt.get("source_types") or []), ("target", index.nodes.get(e.target), rt.get("target_types") or []))
    return [_violation("types", f"{where}: {end} class '{node.node_type}' not in {end}_types {allowed}", e) for end, node, allowed in ends if node is not None and not _class_ok(index, node, allowed)]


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


def _class_ok(index: EdgeIndex, node: EdgeNodeRecord, allowed: list[str]) -> bool:
    if node.node_type == FILE_NODE_TYPE:  # a versioned file is not a document class: the type's model lists do not govern it
        return True
    model = document_model(index, node)
    if not allowed or ("sldb_document" in allowed and model is not None):
        return True
    lineage = [node.node_type] + list(model.semantics.get("base_models", []) if model else [])
    return any(cls in allowed for cls in lineage)
