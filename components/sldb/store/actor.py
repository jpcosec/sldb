"""Who is writing or taking a transition: the `by` of every provenance block and the value of
`actor()` in the rules language.

Resolved per call: an actor made current with `acting_as` (an API caller's explicit `actor=`
while its write or transition runs), else what the CLI's global `--actor` set for the process,
else `SLDB_ACTOR`, else the bare `agent` (docs/architecture/provenance.md §1).
"""

from __future__ import annotations

import os
from collections.abc import Iterator
from contextlib import contextmanager

DEFAULT_ACTOR = "agent"
_SET: list[str] = []
_ACTING: list[str] = []


def set_actor(actor: str | None) -> None:
    """Fix the actor for this process (the CLI's `--actor`); None clears it."""
    _SET.clear()
    if actor:
        _SET.append(actor)


@contextmanager
def acting_as(actor: str | None) -> Iterator[None]:
    """While the block runs, `current_actor()` is `actor` (nothing changes when it is None)."""
    if actor:
        _ACTING.append(actor)
    try:
        yield
    finally:
        if actor:
            _ACTING.pop()


def current_actor(explicit: str | None = None) -> str:
    """`explicit` when given, else the acting actor, else the process actor, else `SLDB_ACTOR`, else `agent`."""
    return explicit or (_ACTING[-1] if _ACTING else None) or (_SET[0] if _SET else None) or os.environ.get("SLDB_ACTOR") or DEFAULT_ACTOR
