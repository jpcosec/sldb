"""A model's `__state_machine__`, read and checked (the declaration; `sldb.api.edges.state_machine`
enforces it and `take_transition` moves it).

The words are SCXML's (W3C State Chart XML): a document is in one state at a time, it leaves it
only by taking a transition, the machine starts in `initial` and a `terminal` edge leads to
`final`. A model declares

    __state_machine__ = {"state": "current_node", "states": "RitualDoc", "history": "history",
                         "initial": "ritual-execution", "final": "complete",
                         "relations": ["task_tests", "task_closes"]}

`state` is the field holding the state (the bare name of a `states` document: `ritual-testing`
is `RitualDoc:ritual-testing`); `history` (optional) is a list field each transition appends its
relation type to; `relations` (optional, default any) are the relation types that are
transitions. Registration refuses a wrong declaration (`model_reference`), as `__inherits__`.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

_KEYS = {"state", "states", "history", "initial", "final", "relations"}


@dataclass(frozen=True)
class StateMachine:
    """A model's `__state_machine__`, checked."""

    state: str
    states: str
    history: str | None = None
    initial: str | None = None
    final: str | None = None
    relations: tuple[str, ...] = ()

    def node(self, value: str) -> str:
        """The export id of the state document a bare state value names."""
        return value if ":" in value else f"{self.states}:{value}"


def machine_of(model_type: Any | None) -> StateMachine | None:
    """The class's `__state_machine__`, checked; None when it declares none.

    Raises:
        ValueError: An unknown key; `state`, `states` missing; `state` or `history` not a field.
    """
    declared = getattr(model_type, "__state_machine__", None) if model_type is not None else None
    if not declared:
        return None
    _check(model_type.__name__, declared, set(getattr(model_type, "model_fields", {}) or {}))
    relations = declared.get("relations") or ()
    return StateMachine(declared["state"], declared["states"], declared.get("history"), declared.get("initial"), declared.get("final"), tuple([relations] if isinstance(relations, str) else relations))


def _check(name: str, declared: dict[str, Any], fields: set[str]) -> None:
    unknown = set(declared) - _KEYS
    if unknown or not declared.get("states") or declared.get("state") not in fields:
        raise ValueError(f"{name}.__state_machine__: needs 'state' (a field of the model) and 'states' (a model), and only the keys {sorted(_KEYS)}; got {sorted(declared)}")
    if declared.get("history") is not None and declared["history"] not in fields:
        raise ValueError(f"{name}.__state_machine__: 'history' must name a field of the model, not {declared['history']!r}")
