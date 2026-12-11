"""The state of a model with `__state_machine__` moves only by `take_transition`.

`take_transition` writes inside `taking(node)`; any other write of `node` that changes its state
or its history is refused (`refuse_untaken_change`), and `state_history_check` checks the same
over a range of git history. The declaration is `sldb.store.edge_index.state_machine`.
"""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any, Iterator

from sldb.core.exceptions import SLDBValidationError
from sldb.store.edge_index.state_machine import StateMachine, machine_of

__all__ = ["StateMachine", "machine_of", "taking", "refuse_untaken_change"]

_TAKING: ContextVar[str | None] = ContextVar("sldb_taking_transition", default=None)


@contextmanager
def taking(node: str) -> Iterator[None]:
    """The writes inside are the transition `take_transition` takes on `node` (`Model:name`)."""
    token = _TAKING.set(node)
    try:
        yield
    finally:
        _TAKING.reset(token)


def refuse_untaken_change(model_type: Any, node: str, before: dict[str, Any] | None, after: dict[str, Any]) -> None:
    """Refuse a write of `node` that moves its state or its history without taking a transition.

    `before` is the payload on disk (None for a new document, which may only start empty or in
    `initial`). Inside `taking(node)` everything passes.

    Raises:
        SLDBValidationError: The state or the history changes outside `take_transition`.
    """
    machine = machine_of(model_type)
    if machine is None or _TAKING.get() == node:
        return
    if before is None:
        _refuse_start(machine, node, after)
        return
    for field in (machine.state, machine.history):
        if field and (before.get(field) or None) != (after.get(field) or None):
            raise SLDBValidationError(f"{node}: {field!r} changes only by taking a transition (sldb edges take), not by a write ({before.get(field)!r} -> {after.get(field)!r})")


def _refuse_start(machine: StateMachine, node: str, after: dict[str, Any]) -> None:
    """A new document starts empty or in `initial`, with no history."""
    if after.get(machine.state) not in (None, "", machine.initial) or (machine.history and after.get(machine.history)):
        raise SLDBValidationError(f"{node}: a new document starts with an empty {machine.state!r} or in {machine.initial!r}, and no {machine.history!r}; it moves only by taking a transition (sldb edges take)")
