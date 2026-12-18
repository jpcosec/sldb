"""The `holding`, `blocked` and `waiting` edges a section's `transitions` add to each row (GD25):
what `edges_holding` and `edges_blocked` answer (GO08/GO09) for the node `from_field` names,
read with the row's projected payload as subject (the payload the index holds, its
`<field>__effective` included, so its `on_transition` rules evaluate on the index as they are)
over the index and rules the whole view shares; `waiting` are the edges leaving that node whose
condition does not hold yet. `from_model` qualifies a bare value; `relation` is one or a list."""

from __future__ import annotations

from typing import Any

from sldb.edges.edge_effects import effects_of
from sldb.views.view_gates import row_gates
from sldb.views.view_rules import row_findings
from sldb.store.graph.language.predicate_documents import payload_holds


def row_transitions(index: Any, rules: Any, export_id: str, payload: dict[str, Any], spec: dict[str, Any]) -> dict[str, Any]:
    """The row's transition keys; with `gates: <key>` also the merged gates (`view_gates`)."""
    result = _row_edges(index, rules, export_id, payload, spec)
    if not spec.get("gates"):
        return result
    relations = spec["relation"] if isinstance(spec["relation"], list) else [spec["relation"]]
    return {**result, **row_gates(result, relations, spec["gates"])}


def _row_edges(index: Any, rules: Any, export_id: str, payload: dict[str, Any], spec: dict[str, Any]) -> dict[str, list]:
    """`{holding, blocked, waiting}` as `edges_holding`/`edges_blocked` dump them; all empty when the
    row has no `from_field` value (nothing to leave from). `rules` is `(shared, on_transition
    rules)`, or None in a store without RuleDoc (then no rule runs and `findings` is absent)."""
    from_id = from_node(payload.get(spec["from_field"]), spec.get("from_model"))
    if from_id is None:
        return {"holding": [], "blocked": [], "waiting": []}
    relations = spec["relation"] if isinstance(spec["relation"], list) else [spec["relation"]]
    leaving = [e for relation in relations for e in index.edges_from(from_id, relation)]
    held = holding_edges(leaving, payload)
    waiting = [e.model_dump() for e in leaving if not payload_holds(e.metadata.get("condition") or "", payload)]
    if rules is None:
        return {"holding": [e.model_dump() for e in held], "blocked": [], "waiting": waiting}
    return {**_judged(held, row_findings(rules[0], rules[1], export_id)), "waiting": waiting}


def _judged(held: list[Any], findings: list[dict[str, Any]]) -> dict[str, list]:
    """The holding edges with the row's rule findings: all `blocked` when one is an error."""
    dumped = [{**e.model_dump(), "findings": findings} for e in held]
    blocked = any(f["level"] == "error" for f in findings)
    return {"holding": [] if blocked else dumped, "blocked": dumped if blocked else []}


def from_node(value: Any, model: str | None) -> str | None:
    """The node a row leaves from: its value, qualified by `model` when bare; None without one."""
    if not isinstance(value, str) or not value:
        return None
    return f"{model}:{value}" if model and ":" not in value else value


def holding_edges(leaving: list[Any], subject: dict[str, Any]) -> list[Any]:
    """The edges of `leaving` whose condition holds on `subject`, each with its `effects`."""
    held = [e for e in leaving if payload_holds(e.metadata.get("condition") or "", subject)]
    effects = [effects_of(e.metadata.get("attributes"), subject) for e in held]
    return [e.model_copy(update={"effects": f}) for e, f in zip(held, effects) if f is not None]
