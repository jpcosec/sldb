"""`validate_state`."""

from __future__ import annotations

from sldb.models.notation.diagram_specs.state import StateDiagram
from sldb.models.notation.diagram_specs.validator.containment import check_containment_cycles
from sldb.notations.exceptions import ValidationError


def _contains_parents(d: StateDiagram) -> dict[str, str]:
    """El padre de cada estado contenido; el árbol de `contains` debe ser un árbol."""
    ids = {s.id for s in d.data.states}
    parent: dict[str, str] = {}
    for state in d.data.states:
        for child in state.contains or []:
            if child not in ids:
                raise ValidationError(f"State '{state.id}' contains unknown state '{child}' in {d.id}")
            if child == state.id:
                raise ValidationError(f"State '{state.id}' contains itself in {d.id}")
            if child in parent:
                raise ValidationError(
                    f"State '{child}' is contained by both '{parent[child]}' and '{state.id}' in {d.id}")
            parent[child] = state.id
    return parent


def _descendants(root: str, children: dict[str, list[str]]) -> set[str]:
    """Descendientes estrictos de un estado por `contains` (regiones incluidas)."""
    out: set[str] = set()
    pending = list(children.get(root, []))
    while pending:
        current = pending.pop()
        if current not in out:
            out.add(current)
            pending.extend(children.get(current, []))
    return out


def _check_scxml_states(d: StateDiagram, parent: dict[str, str], by_id: dict) -> None:
    """Forma de los estados SCXML declarados (parallel, initial por compuesto, final/donedata, history).

    Solo se comprueba lo declarado: un compuesto sin `initial` sigue validando como antes (la
    inicial por defecto la resuelve el ejecutor/exportador); si declara una, debe ser un hijo."""
    for state in d.data.states:
        contained = list(state.contains or [])
        if state.parallel:
            if len(contained) < 2:
                raise ValidationError(
                    f"Parallel state '{state.id}' must contain at least two regions in {d.id}")
            if state.initial is not None:
                raise ValidationError(
                    f"Parallel state '{state.id}' has no single initial in {d.id}: all its regions are entered")
        if state.initial is not None:
            if state.initial not in contained:
                raise ValidationError(
                    f"Initial state '{state.initial}' of composite '{state.id}' is not in its contains in {d.id}")
            if by_id[state.initial].history is not None:
                raise ValidationError(
                    f"Initial state '{state.initial}' of composite '{state.id}' is a history state in {d.id}")
        if state.final and contained:
            raise ValidationError(f"Final state '{state.id}' must be a leaf in {d.id}")
        if state.donedata is not None and not state.final:
            raise ValidationError(f"State '{state.id}' carries donedata but is not final in {d.id}")
        if state.history is not None:
            if contained:
                raise ValidationError(f"History state '{state.id}' must be a leaf in {d.id}")
            if state.final or state.parallel:
                raise ValidationError(
                    f"History state '{state.id}' cannot be final or parallel in {d.id}")
            if state.id not in parent:
                raise ValidationError(
                    f"History state '{state.id}' must be contained by a composite state in {d.id}")


def _check_transitions(d: StateDiagram, by_id: dict, children: dict[str, list[str]]) -> None:
    """Transiciones SCXML: `type=internal` solo desde un compuesto a un descendiente, y un
    estado final declarado no tiene transiciones de salida."""
    for t in d.data.transitions:
        if by_id[t.from_].final:
            raise ValidationError(f"Final state '{t.from_}' has an outgoing transition in {d.id}")
        if t.type == "internal":
            if not children[t.from_]:
                raise ValidationError(
                    f"Internal transition from '{t.from_}' requires a composite source state in {d.id}")
            if t.to not in _descendants(t.from_, children):
                raise ValidationError(
                    f"Internal transition '{t.from_}' -> '{t.to}': target must be a descendant of the source in {d.id}")


def _reachable(d: StateDiagram, parent: dict[str, str], children: dict[str, list[str]]) -> set[str]:
    """Estados alcanzables desde `initial`: las transiciones y, en ambos sentidos, la
    contención (entrar a un compuesto alcanza a sus subestados y a las regiones de un
    `parallel` —todas— y estar en un subestado alcanza a su contenedor)."""
    outgoing: dict[str, list[str]] = {}
    for t in d.data.transitions:
        outgoing.setdefault(t.from_, []).append(t.to)
    reachable, pending = {d.data.initial}, [d.data.initial]
    while pending:
        current = pending.pop()
        neighbours = [*outgoing.get(current, []), *children.get(current, [])]
        if current in parent:
            neighbours.append(parent[current])
        for nxt in neighbours:
            if nxt not in reachable:
                reachable.add(nxt)
                pending.append(nxt)
    return reachable


def validate_state(d: StateDiagram) -> None:
    """Inicial y extremos de transición conocidos, árbol de `contains` bien formado, una
    sola inicial por región y todo estado final alcanzable.

    Una región es un grupo de hermanos: los estados de primer nivel o los `contains` de un
    compuesto. El inicial del diagrama debe ser un estado de primer nivel; si estuviera
    contenido, su región tendría uno y la de arriba quedaría sin el suyo. Cada compuesto puede
    además declarar su propio `initial` entre sus hijos (SCXML), y un `parallel` no tiene
    ninguno: entran todas sus regiones. Un estado final es una hoja sin transición de salida;
    declarado con `final: true` puede llevar `donedata`, y un `history` es un pseudostado hoja
    contenido en el compuesto cuya configuración restaura."""
    seen: set[str] = set()
    for state in d.data.states:
        if state.id in seen:
            raise ValidationError(f"Duplicate state '{state.id}' in {d.id}")
        seen.add(state.id)
    ids = seen
    if d.data.initial not in ids:
        raise ValidationError(f"Initial state '{d.data.initial}' not in states in {d.id}")
    for t in d.data.transitions:
        if t.from_ not in ids:
            raise ValidationError(f"Transition 'from' references unknown state '{t.from_}' in {d.id}")
        if t.to not in ids:
            raise ValidationError(f"Transition 'to' references unknown state '{t.to}' in {d.id}")
    parent = _contains_parents(d)
    check_containment_cycles(parent, ids, "State", d.id)
    if d.data.initial in parent:
        raise ValidationError(
            f"Initial state '{d.data.initial}' is contained by '{parent[d.data.initial]}': each region "
            f"has a single initial and the diagram initial must be a top-level state in {d.id}")
    children = {s.id: list(s.contains or []) for s in d.data.states}
    by_id = {s.id: s for s in d.data.states}
    _check_scxml_states(d, parent, by_id)
    _check_transitions(d, by_id, children)
    has_outgoing = {t.from_ for t in d.data.transitions}
    reachable = _reachable(d, parent, children)
    for state in d.data.states:
        if state.history is not None:
            continue  # pseudostado: no es un final, aunque no tenga salida declarada
        if not children[state.id] and state.id not in has_outgoing and state.id not in reachable:
            raise ValidationError(
                f"Final state '{state.id}' is unreachable from initial state '{d.data.initial}' in {d.id}")
