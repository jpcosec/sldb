"""El árbol de `contains` de un diagrama de estados: el padre de cada estado contenido."""

from __future__ import annotations

from sldb.models.notation.diagram_specs.state import StateDiagram
from sldb.notations.exceptions import ValidationError


def _register_child(parent: dict[str, str], diagram_id: str, state, child: str, known: set[str]) -> None:
    """Registra `state` como padre de `child`, o el error de contención que corresponda."""
    if child not in known:
        raise ValidationError(f"State '{state.id}' contains unknown state '{child}' in {diagram_id}")
    if child == state.id:
        raise ValidationError(f"State '{state.id}' contains itself in {diagram_id}")
    if child in parent:
        raise ValidationError(f"State '{child}' is contained by both '{parent[child]}' and '{state.id}' in {diagram_id}")
    parent[child] = state.id


def contains_parents(d: StateDiagram) -> dict[str, str]:
    """El padre de cada estado contenido; el árbol de `contains` debe ser un árbol."""
    known = {s.id for s in d.data.states}
    parent: dict[str, str] = {}
    for state in d.data.states:
        for child in state.contains or []:
            _register_child(parent, d.id, state, child, known)
    return parent
