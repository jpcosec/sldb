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


def _reachable(d: StateDiagram, parent: dict[str, str], children: dict[str, list[str]]) -> set[str]:
    """Estados alcanzables desde `initial`: las transiciones y, en ambos sentidos, la
    contención (entrar a un compuesto alcanza a sus subestados —el modelo no declara una
    inicial por compuesto— y estar en un subestado alcanza a su contenedor)."""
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
    compuesto. El único inicial declarado es el del diagrama, así que debe ser un estado de
    primer nivel; si estuviera contenido, su región tendría uno y la de arriba quedaría sin
    el suyo. Un estado final es una hoja (sin `contains`) sin transición de salida."""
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
    has_outgoing = {t.from_ for t in d.data.transitions}
    reachable = _reachable(d, parent, children)
    for state in d.data.states:
        if not children[state.id] and state.id not in has_outgoing and state.id not in reachable:
            raise ValidationError(
                f"Final state '{state.id}' is unreachable from initial state '{d.data.initial}' in {d.id}")
