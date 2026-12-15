"""One command of a long-lived process (the resident, `sldb.resident`), for the checks a read
repeats against the files on disk. Pure in-process state (stdlib only, it knows nothing of
sldb), so it lives in the lowest layer (`ports`) and every layer above can use it directly.

A read of the edge index compares every tracked file's stat with its shard (`live_stale`), on
every call: a command that reads the index five times stats every file five times. Inside a
command scope such a check may be kept for the rest of the command while the store's index
generation holds (every write through sldb moves it): a hand edit made mid-command is seen by
the next command, the guarantee `runtime_cache_signature` already gives per operation. With no
scope open (a one-shot CLI process, a server, the tests) nothing is kept and every read checks.
"""

from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Callable, Iterator, TypeVar
from sldb.ports.process_caches import register_process_cache

T = TypeVar("T")

_CURRENT: list[object] = []


@contextmanager
def command_scope() -> Iterator[object]:
    token = object()
    _CURRENT.append(token)
    try:
        yield token
    finally:
        _CURRENT.pop()


def current() -> object | None:
    """The open command's token; None outside every scope."""
    return _CURRENT[-1] if _CURRENT else None


_MEMOS = register_process_cache("ports.command_scope._MEMOS", {}, clear_all_for_store=True)


def memo(name: str) -> dict | None:
    """A dict named `name` that lives as long as the open command scope (emptied when a new
    one opens); None outside every scope, where the caller keeps nothing."""
    scope = current()
    if scope is None:
        return None
    hit = _MEMOS.get(name)
    if hit is None or hit[0] is not scope:
        hit = _MEMOS[name] = (scope, {})
    return hit[1]


def remembered(name: str, key: Any, compute: Callable[[], T], keep: Callable[[T], bool] = lambda _value: True) -> T:
    """`compute()`, kept under `key` in the memo `name` for the rest of the command when
    `keep(value)`; outside every scope always `compute()`."""
    kept = memo(name)
    if kept is not None and key in kept:
        return kept[key]
    value = compute()
    if kept is not None and keep(value):
        kept[key] = value
    return value
