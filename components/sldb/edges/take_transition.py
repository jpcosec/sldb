"""Take one transition of a document's state machine (`__state_machine__`, pedido C2 de deskops).

One call does what a consumer used to do by hand: read the document, find the edges leaving
its state whose condition holds (`edges_holding.transition`, with its `on_transition` rules),
take the first one, apply the edge's effects (`sets`), move the state field to the edge's
target (or to `final` when the edge is `terminal`), append the relation type to the history
(`<relation>: <note>` with a note), and write it in one `save_document_payload` (so `on_write`
runs and a transaction covers it). The edge taken comes back with its attributes: the consumer
runs its own hooks after the write.

A state names a document of the machine's `states` model: the local one first, else the only
one with that name in a directly linked store (a package that owns the graph). A transition is
an authored edge (a RelationDoc) into a document of `states`; one whose attributes say
`manual: true` is taken only when its relation is named.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from sldb.store.actor import acting_as
from sldb.stores.documents.document_payload import runtime_document
from sldb.edges.apply_effects import apply_effects
from sldb.edges.edges_holding import transition
from sldb.stores.state_machine import StateMachine, machine_of, taking
from sldb.edges.transition_edges import bare_state, eligible, state_node, waiting
from sldb.stores.open_store import open_store
from sldb.core.exceptions import SLDBDocumentTargetError


class TakenTransition(BaseModel):
    """What `take_transition` did: the transition taken, or why none was."""

    document: str = Field(description="The document, `Model:name`.")
    taken: bool = Field(description="Whether a transition was taken (and, unless dry_run, written).")
    source: str = Field(description="The state the document was in.")
    target: str | None = Field(default=None, description="The state it is in now (`final` after a terminal edge).")
    relation: str | None = Field(default=None, description="The relation type of the edge taken.")
    attributes: dict[str, Any] = Field(default_factory=dict, description="The attributes of the edge taken (its hooks, for the consumer).")
    findings: list[dict[str, Any]] = Field(default_factory=list, description="The on_transition findings: the alerts of a taken edge, the errors that blocked them all.")
    waiting: list[dict[str, Any]] = Field(default_factory=list, description="The edges leaving the state that do not hold: `{relation, target, condition}`.")
    alerts: list[dict[str, Any]] = Field(default_factory=list, description="The on_write alerts of the write.")
    dry_run: bool = Field(default=False, description="Nothing was written.")


def take_transition(store: str | Path | None, document: str, relation: str | None = None, note: str | None = None, pythonpath: str | None = None, actor: str | None = None, dry_run: bool = False) -> TakenTransition:
    """Take the first transition out of `document`'s state whose condition holds.

    Args:
        store: The store (path, alias, or None to discover it).
        document: The local document: name, `Model/name` or path (`A:b` names `b` in the linked store `A`).
        relation: Take only an edge of this relation type (a `manual` edge needs it).
        note: Appended to the history entry as `<relation>: <note>`.
        dry_run: Report what would be taken; write nothing.

    Raises:
        SLDBDocumentTargetError: Unknown document, a model without `__state_machine__`, a state
            that names no document, or a document already in `final`.
    """
    with acting_as(actor):
        return _taken(store, document, relation, note, pythonpath, actor, dry_run)


def _taken(store: str | Path | None, document: str, relation: str | None, note: str | None, pythonpath: str | None, actor: str | None, dry_run: bool) -> TakenTransition:
    """`take_transition`, with `actor` already the acting actor (`actor()` in the rules sees it)."""
    store_path = open_store(store, mode="readonly").store_path
    doc = runtime_document(store_path, pythonpath, document)
    node, machine = f"{doc.model_name}:{doc.name}", machine_of(doc.model_type)
    source = _source(node, doc, machine)
    state = state_node(store_path, machine, source)
    held, findings = transition(store_path, state, doc.payload, relation, True, (), node)
    errors = [f for f in findings or [] if f.level == "error"]
    takeable = [] if errors else [e for e in held if eligible(e, machine, relation)]
    result = TakenTransition(document=node, taken=False, source=source, findings=[f.as_dict() for f in (errors or findings or [])], waiting=waiting(store_path, state, held, machine, relation), dry_run=dry_run)
    return _take(store_path, doc, machine, takeable[0], result, note, pythonpath, actor) if takeable else result


def _source(node: str, doc: Any, machine: StateMachine | None) -> str:
    """The state the document is in; a model without a machine, or a document in `final`, has none to leave."""
    if machine is None:
        raise SLDBDocumentTargetError(f"{node}: model {doc.model_name} declares no __state_machine__")
    source = str(doc.payload.get(machine.state) or machine.initial or "")
    if not source or (machine.final and source == machine.final):
        raise SLDBDocumentTargetError(f"{node}: {machine.state!r} is {source or 'empty'!r}; no transition leaves it")
    return source


def _take(store_path: Path, doc: Any, machine: StateMachine, edge: Any, result: TakenTransition, note: str | None, pythonpath: str | None, actor: str | None) -> TakenTransition:
    from sldb.stores.documents.payload_save import save_document_payload

    target, payload = _moved(doc, machine, edge, note)
    update = {"taken": True, "target": target, "relation": edge.relation, "attributes": dict(edge.metadata.get("attributes") or {})}
    if not result.dry_run:
        with taking(result.document):
            update["alerts"] = save_document_payload(store_path, doc.model_name, doc.name, payload, pythonpath, actor).alerts
    return result.model_copy(update=update)


def _moved(doc: Any, machine: StateMachine, edge: Any, note: str | None) -> tuple[str, dict[str, Any]]:
    """The state the edge leads to and the payload after it: its `sets`, the state, the history."""
    effects = edge.effects or {}
    target = machine.final if effects.get("terminal") and machine.final else bare_state(edge.target)
    sets = {**(effects.get("sets") or {}), machine.state: target}
    if machine.history:
        sets[machine.history] = [*(doc.payload.get(machine.history) or []), f"{edge.relation}: {note}" if note else edge.relation]
    return target, apply_effects(doc.payload, {"sets": sets}, doc.model_type)
