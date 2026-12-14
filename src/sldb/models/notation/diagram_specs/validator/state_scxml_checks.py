"""La forma SCXML declarada de los estados y las transiciones de un diagrama de estados."""

from __future__ import annotations

from sldb.models.notation.diagram_specs.state import StateDiagram
from sldb.models.notation.diagram_specs.validator.state_reachability import descendants
from sldb.notations.exceptions import ValidationError


def _check_parallel(state, d: StateDiagram) -> None:
    """Un estado `parallel` contiene al menos dos regiones y no declara un único `initial`."""
    if not state.parallel:
        return
    if len(state.contains or []) < 2:
        raise ValidationError(f"Parallel state '{state.id}' must contain at least two regions in {d.id}")
    if state.initial is not None:
        raise ValidationError(
            f"Parallel state '{state.id}' has no single initial in {d.id}: all its regions are entered")


def _check_initial(state, d: StateDiagram, contained: list[str], by_id: dict) -> None:
    """El `initial` declarado de un compuesto es uno de sus hijos y no un estado `history`."""
    if state.initial is None:
        return
    if state.initial not in contained:
        raise ValidationError(f"Initial state '{state.initial}' of composite '{state.id}' is not in its contains in {d.id}")
    if by_id[state.initial].history is not None:
        raise ValidationError(f"Initial state '{state.initial}' of composite '{state.id}' is a history state in {d.id}")


def _check_final_and_history(state, d: StateDiagram, parent: dict[str, str], contained: list[str]) -> None:
    """Un `final` es hoja, `donedata` solo va con `final`, y un `history` es una hoja contenida y no final ni parallel."""
    if state.final and contained:
        raise ValidationError(f"Final state '{state.id}' must be a leaf in {d.id}")
    if state.donedata is not None and not state.final:
        raise ValidationError(f"State '{state.id}' carries donedata but is not final in {d.id}")
    if state.history is not None:
        _check_history(state, d, parent, contained)


def _check_history(state, d: StateDiagram, parent: dict[str, str], contained: list[str]) -> None:
    """Un `history` es una hoja contenida en un compuesto, y ni final ni parallel."""
    if contained:
        raise ValidationError(f"History state '{state.id}' must be a leaf in {d.id}")
    if state.final or state.parallel:
        raise ValidationError(f"History state '{state.id}' cannot be final or parallel in {d.id}")
    if state.id not in parent:
        raise ValidationError(f"History state '{state.id}' must be contained by a composite state in {d.id}")


def check_scxml_states(d: StateDiagram, parent: dict[str, str], by_id: dict) -> None:
    """Forma de los estados SCXML declarados (parallel, initial por compuesto, final/donedata, history).

    Solo se comprueba lo declarado: un compuesto sin `initial` sigue validando como antes (la
    inicial por defecto la resuelve el ejecutor/exportador); si declara una, debe ser un hijo."""
    for state in d.data.states:
        contained = list(state.contains or [])
        _check_parallel(state, d)
        _check_initial(state, d, contained, by_id)
        _check_final_and_history(state, d, parent, contained)


def _check_internal_transition(t, d: StateDiagram, children: dict[str, list[str]]) -> None:
    """Una transición `internal` sale de un compuesto y llega a un descendiente suyo."""
    if not children[t.from_]:
        raise ValidationError(f"Internal transition from '{t.from_}' requires a composite source state in {d.id}")
    if t.to not in descendants(t.from_, children):
        raise ValidationError(
            f"Internal transition '{t.from_}' -> '{t.to}': target must be a descendant of the source in {d.id}")


def check_transitions(d: StateDiagram, by_id: dict, children: dict[str, list[str]]) -> None:
    """Transiciones SCXML: `type=internal` solo desde un compuesto a un descendiente, y un
    estado final declarado no tiene transiciones de salida."""
    for t in d.data.transitions:
        if by_id[t.from_].final:
            raise ValidationError(f"Final state '{t.from_}' has an outgoing transition in {d.id}")
        if t.type == "internal":
            _check_internal_transition(t, d, children)
