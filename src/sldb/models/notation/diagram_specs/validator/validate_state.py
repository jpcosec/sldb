"""`validate_state`."""

from __future__ import annotations

from sldb.models.notation.diagram_specs.state import StateDiagram
from sldb.models.notation.diagram_specs.validator.containment import check_containment_cycles
from sldb.models.notation.diagram_specs.validator.state_containment import contains_parents
from sldb.models.notation.diagram_specs.validator.state_reachability import check_final_states_reachable
from sldb.models.notation.diagram_specs.validator.state_scxml_checks import check_scxml_states, check_transitions
from sldb.notations.exceptions import ValidationError


def _unique_state_ids(d: StateDiagram) -> set[str]:
    """Los ids de los estados, sin duplicados."""
    seen: set[str] = set()
    for state in d.data.states:
        if state.id in seen:
            raise ValidationError(f"Duplicate state '{state.id}' in {d.id}")
        seen.add(state.id)
    return seen


def _require_known_endpoints(d: StateDiagram, ids: set[str]) -> None:
    """El inicial del diagrama y los extremos de cada transición nombran estados conocidos."""
    if d.data.initial not in ids:
        raise ValidationError(f"Initial state '{d.data.initial}' not in states in {d.id}")
    for t in d.data.transitions:
        if t.from_ not in ids:
            raise ValidationError(f"Transition 'from' references unknown state '{t.from_}' in {d.id}")
        if t.to not in ids:
            raise ValidationError(f"Transition 'to' references unknown state '{t.to}' in {d.id}")


def _require_top_level_initial(d: StateDiagram, parent: dict[str, str]) -> None:
    """El inicial del diagrama es de primer nivel: una región por inicial, y la de arriba no queda sin el suyo."""
    if d.data.initial in parent:
        raise ValidationError(
            f"Initial state '{d.data.initial}' is contained by '{parent[d.data.initial]}': each region "
            f"has a single initial and the diagram initial must be a top-level state in {d.id}")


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
    ids = _unique_state_ids(d)
    _require_known_endpoints(d, ids)
    parent = contains_parents(d)
    check_containment_cycles(parent, ids, "State", d.id)
    _require_top_level_initial(d, parent)
    children = {s.id: list(s.contains or []) for s in d.data.states}
    by_id = {s.id: s for s in d.data.states}
    check_scxml_states(d, parent, by_id)
    check_transitions(d, by_id, children)
    check_final_states_reachable(d, parent, children)
