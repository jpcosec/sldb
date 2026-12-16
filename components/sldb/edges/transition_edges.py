"""Which edges of the store's graph are a document's transitions (`take_transition`,
`state_history_check`): the state node a value names, the authored edges into a `states`
document, the ones a call may take and the ones still waiting.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.edge_reading import edges_from, load_edge_index
from sldb.stores.state_machine import StateMachine
from sldb.core.exceptions import SLDBDocumentTargetError
from sldb.store.query import _linked_stores
from sldb.store.edge_index.node_id_parts import export_of, is_document, model_of
from sldb.store.edge_index.node_ids import doc_node_id



def state_node(store_path: Path, machine: StateMachine, value: str) -> str:
    """The export id of the state `value` names: local first, else the only linked one."""
    local = machine.node(value)
    index = load_edge_index(store_path, True)
    if index.node(doc_node_id(local)) is not None:
        return local
    linked = [f"{alias}:{local}" for _, alias in _linked_stores(store_path) if index.node(doc_node_id(f"{alias}:{local}")) is not None]
    if len(linked) != 1:
        raise SLDBDocumentTargetError(f"State {value!r}: {'no' if not linked else 'more than one'} {machine.states} document has that name ({', '.join(linked) or local})")
    return linked[0]


def eligible(edge: Any, machine: StateMachine, relation: str | None) -> bool:
    manual = bool((edge.metadata.get("attributes") or {}).get("manual"))
    if not is_transition(edge, machine):
        return False
    if relation is not None:
        return edge.relation == relation
    return not manual and (not machine.relations or edge.relation in machine.relations)


def waiting(store_path: Path, state: str, held: list[Any], machine: StateMachine, relation: str | None) -> list[dict[str, Any]]:
    taken = {(e.relation, e.target) for e in held}
    edges = [e for e in edges_from(store_path, state, relation, True) if (e.relation, e.target) not in taken]
    return [{"relation": e.relation, "target": bare_state(e.target), "condition": e.metadata.get("condition") or ""} for e in edges if is_transition(e, machine) and (not machine.relations or e.relation in machine.relations)]


def is_transition(edge: Any, machine: StateMachine) -> bool:
    """Whether the edge is a transition: authored (a RelationDoc, which carries the condition and
    the attributes) and leading to a document of the machine's `states` model."""
    if edge.metadata.get("origin") != "relation_doc" or not is_document(edge.target):
        return False
    return model_of(edge.target) == machine.states


def bare_state(target: str) -> str:
    """The state value an edge target names: the document name of `[alias:]st/Model/name`."""
    return export_of(target).rsplit(":", 1)[-1]


def targets(store_path: Path, machine: StateMachine, state: str, relation: str | None) -> list[str]:
    """The states the authored edges out of `state` (of `relation`, any when None) lead to; a
    `terminal` one leads to `final`."""
    if not state or (machine.final and state == machine.final):
        return []
    try:
        source = state_node(store_path, machine, state)
    except SLDBDocumentTargetError:
        return []
    return [lands(machine, e) for e in edges_from(store_path, source, relation, True) if is_transition(e, machine)]


def lands(machine: StateMachine, edge: Any) -> str:
    """The state a transition leads to: `final` for a `terminal` edge, else its target."""
    terminal = bool((edge.metadata.get("attributes") or {}).get("terminal"))
    return machine.final if terminal and machine.final else bare_state(edge.target)
