"""`on_write` (GO08, rules.md §9): the rules a write must pass before anything is persisted.

A step of `save_document_payload`, right after the document anchors are pinned (GO07): the rule
reads the pinned payload, with the anchors' states (`<field>__anchor_state`) as the index would
compose them; paths follow the index as it is before the write. An `error` finding refuses the
write (`SLDBRuleViolationError`, nothing written); alerts are routed (`sldb.core.finding_route`)
whether the write passes or not. The document and its neighbours enter the dirty set.
The built-in family `builtin:tag_namespace:*` (GD27) runs beside the RuleDocs, also in a store
that registers none but declares `tag_namespaces`. A transaction may carry tolerated findings
per node (`TransactionState.tolerate_findings`, registered by `rewrite_references`): an error
identical to a tolerated one does not refuse the write, so a rewrite is only judged on what it
changes; a new error still refuses it. Without a transaction nothing is tolerated.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from sldb.api.edges.edge_reading import model_type_of
from sldb.api.rules.builtin_tag_findings import family_findings
from sldb.api.rules.builtin_tag_rules import tag_rules
from sldb.api.rules.dirty_set import mark_dirty
from sldb.api.rules.rule_graph import rule_graph
from sldb.api.rules.rules_on_transition import has_rules, payload_findings
from sldb.core.exceptions import SLDBRuleViolationError
from sldb.core.finding import split
from sldb.core.finding_route import route
from sldb.store.edge_index.declared_references import declared_reference_edges
from sldb.store.edge_index.doc_anchor_edges import doc_anchor_edges
from sldb.store.edge_index.node_ids import doc_node_id
from sldb.store.edge_index.doc_anchor_states import SUFFIX, field_states, store_current
from sldb.store.model_contract import doc_anchor_fields


def check_on_write(store_path: Path, model_type: type, node: str, payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Evaluate the `on_write` rules on `node` (`Model:name`) as `payload`; raise on an error.

    Returns the alerts of the write as `Finding.as_dict()` (they are also routed)."""
    return check_on_write_batch(store_path, [(model_type, node, payload)])


def check_on_write_batch(store_path: Path, items: list[tuple[type, str, dict[str, Any]]], tolerated: Mapping[str, Iterable[Any]] | None = None) -> list[dict[str, Any]]:
    """Evaluate `on_write` rules for all `(model_type, node, payload)` items sharing one `rule_graph`.

    `tolerated` (per node) subtracts pre-existing errors from the ones found, one per tolerated
    finding; without it, the tolerated findings of the open transaction over `store_path` apply
    (see the module)."""
    if not items:
        return []
    declared = has_rules(store_path)
    if not declared and not tag_rules(store_path):
        return []
    tolerated = _transaction_tolerated(store_path) if tolerated is None else tolerated
    graph = rule_graph(store_path, None)
    all_errors: list[Any] = []
    all_alerts: list[Any] = []
    for model_type, node, payload in items:
        read = anchored(store_path, model_type, payload)
        scoped = graph.with_edges(node, payload_edges(node, model_type, payload))
        errors, alerts = split(_write_findings(scoped, node, read, declared))
        _settle(store_path, scoped, node, alerts)
        all_errors.extend(_without_tolerated(errors, tolerated.get(node, ())))
        all_alerts.extend(alerts)
    if all_errors:
        raise SLDBRuleViolationError(all_errors)
    return [a.as_dict() for a in all_alerts]


def on_write_errors(store_path: Path, model_type: type, node: str, payload: dict[str, Any]) -> list[Any]:
    """The `error` findings `check_on_write` would raise for `payload`, without raising, settling
    (dirty set) or routing alerts: the baseline a rewrite tolerates (see the module)."""
    declared = has_rules(store_path)
    if not declared and not tag_rules(store_path):
        return []
    graph = rule_graph(store_path, None)
    read = anchored(store_path, model_type, payload)
    scoped = graph.with_edges(node, payload_edges(node, model_type, payload))
    errors, _alerts = split(_write_findings(scoped, node, read, declared))
    return errors


def _without_tolerated(errors: list[Any], tolerated: Iterable[Any]) -> list[Any]:
    """`errors` minus one occurrence per tolerated finding. Identity is (level, code, subject,
    what) — the problem stated — not the whole finding: the `document`/`fix` vary with the
    moment of the write (a text replacement untracks and re-tracks its document around the
    check that follows), and that is not a new error."""
    remaining = Counter(_identity(f) for f in tolerated)
    kept = []
    for finding in errors:
        if remaining[_identity(finding)]:
            remaining[_identity(finding)] -= 1
        else:
            kept.append(finding)
    return kept


def _identity(finding: Any) -> Any:
    return (finding.level, finding.code, finding.subject, finding.what) if hasattr(finding, "what") else finding


def _transaction_tolerated(store_path: Path) -> Mapping[str, Iterable[Any]]:
    """The tolerated findings the transaction open over `store_path` carries, or none."""
    from sldb.api.documents.transaction_state import active_state

    state = active_state(store_path)
    return state.tolerated_findings if state is not None else {}


def _settle(store_path: Path, graph: Any, node: str, alerts: list[Any]) -> None:
    """The document and its neighbours enter the dirty set; the alerts are routed."""
    mark_dirty(store_path, graph.index, node)
    route(alerts)


def _write_findings(graph: Any, node: str, read: dict[str, Any], declared: bool) -> list[Any]:
    """The `on_write` findings of the RuleDocs (when declared) plus the built-in tag family."""
    found = payload_findings(graph, "on_write", node, read) if declared else []
    return found + family_findings(graph.with_payload(node, read), [node])


def payload_edges(node: str, model_type: type, payload: dict[str, Any]) -> list[Any]:
    """The outgoing edges `payload` declares (`__references__`, `__containment__`, `__doc_anchors__`),
    built as the edge index builds them for a document."""
    model, name = node.rsplit(":", 1)
    return declared_reference_edges(model, name, model_type, payload) + doc_anchor_edges(doc_node_id(node), model_type, payload)


def anchored(store_path: Path, model_type: type, payload: dict[str, Any]) -> dict[str, Any]:
    """`payload` with the state of each of its `__doc_anchors__` fields, as the index adds it."""
    names = [name for name in doc_anchor_fields(model_type) if payload.get(name)]
    if not names:
        return payload
    current = store_current(store_path, model_type_of)
    return {**payload, **{name + SUFFIX: field_states(payload[name], current) for name in names}}
