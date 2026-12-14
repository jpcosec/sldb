"""Qué estados de un diagrama de estados se alcanzan desde el inicial, y qué finales quedan fuera."""

from __future__ import annotations

from sldb.models.notation.diagram_specs.state import StateDiagram
from sldb.notations.exceptions import ValidationError


def descendants(root: str, children: dict[str, list[str]]) -> set[str]:
    """Descendientes estrictos de un estado por `contains` (regiones incluidas)."""
    out: set[str] = set()
    pending = list(children.get(root, []))
    while pending:
        current = pending.pop()
        if current not in out:
            out.add(current)
            pending.extend(children.get(current, []))
    return out


def _outgoing_by_source(d: StateDiagram) -> dict[str, list[str]]:
    """Las transiciones del diagrama indexadas por su estado origen."""
    outgoing: dict[str, list[str]] = {}
    for t in d.data.transitions:
        outgoing.setdefault(t.from_, []).append(t.to)
    return outgoing


def _neighbours(current: str, outgoing: dict, children: dict, parent: dict) -> list[str]:
    """Los vecinos de un estado alcanzable: destinos de sus transiciones, sus hijos y su contenedor."""
    neighbours = [*outgoing.get(current, []), *children.get(current, [])]
    if current in parent:
        neighbours.append(parent[current])
    return neighbours


def reachable_states(d: StateDiagram, parent: dict[str, str], children: dict[str, list[str]]) -> set[str]:
    """Estados alcanzables desde `initial`: las transiciones y, en ambos sentidos, la
    contención (entrar a un compuesto alcanza a sus subestados y a las regiones de un
    `parallel` —todas— y estar en un subestado alcanza a su contenedor)."""
    outgoing = _outgoing_by_source(d)
    reachable, pending = {d.data.initial}, [d.data.initial]
    while pending:
        current = pending.pop()
        for nxt in _neighbours(current, outgoing, children, parent):
            if nxt not in reachable:
                reachable.add(nxt)
                pending.append(nxt)
    return reachable


def check_final_states_reachable(d: StateDiagram, parent: dict[str, str], children: dict[str, list[str]]) -> None:
    """Todo estado final (hoja sin salida, salvo pseudostado `history`) se alcanza desde el inicial."""
    has_outgoing = {t.from_ for t in d.data.transitions}
    reachable = reachable_states(d, parent, children)
    for state in d.data.states:
        if state.history is not None:
            continue  # pseudostado: no es un final, aunque no tenga salida declarada
        if not children[state.id] and state.id not in has_outgoing and state.id not in reachable:
            raise ValidationError(
                f"Final state '{state.id}' is unreachable from initial state '{d.data.initial}' in {d.id}")
