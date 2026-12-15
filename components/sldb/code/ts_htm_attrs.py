"""Attributes of one opening tag of an `html` template, read over its flat text (`ts_htm`): each
`${expr}` is a `\x00N\x00` mark; a value is `("lit", text)`, `("expr", node)` or `("none", None)`."""

from __future__ import annotations

import re
from typing import Any

_ATTR = re.compile(r"[^\s=/>]+")
_WORD = re.compile(r"[^\s>]+")
MARK = "\x00"


def attrs_of(flat: str, pos: int, exprs: list[Any]) -> tuple[list[tuple[str, tuple[str, Any]]], int]:
    """The attributes up to `>`/`/>` (a `${...}` spread is skipped) and where the tag ends."""
    attrs = []
    while pos < len(flat):
        pos = skip_ws(flat, pos)
        if pos >= len(flat) or flat[pos] == ">" or flat.startswith("/>", pos):
            break
        entry, pos = _next_attr(flat, pos, exprs)
        if entry is not None:
            attrs.append(entry)
    return attrs, past_tag(flat, pos)


def _next_attr(flat: str, pos: int, exprs: list[Any]) -> tuple[tuple[str, tuple[str, Any]] | None, int]:
    """One attribute at `pos`; a `${...}` mark (a spread) gives None and is skipped."""
    return (None, past_mark(flat, pos)) if flat[pos] == MARK else one_attr(flat, pos, exprs)


def past_tag(flat: str, pos: int) -> int:
    """The index just past the `>`/`/>` at `pos` (or `pos` at the end of the text)."""
    if flat.startswith("/>", pos):
        return pos + 2
    return pos + 1 if pos < len(flat) and flat[pos] == ">" else pos


def one_attr(flat: str, pos: int, exprs: list[Any]) -> tuple[tuple[str, tuple[str, Any]] | None, int]:
    """One `name`/`name=value` attribute at `pos`, or None (advancing one char) when there is none."""
    m = _ATTR.match(flat, pos)
    if m is None:
        return None, pos + 1
    value, nxt = attr_value(flat, m.end(), exprs)
    return (m.group(), value), nxt


def attr_value(flat: str, pos: int, exprs: list[Any]) -> tuple[tuple[str, Any], int]:
    """The value after an optional `=`: quoted, `${expr}`, bare word, or `("none", None)`."""
    pos = skip_ws(flat, pos)
    if pos >= len(flat) or flat[pos] != "=":
        return ("none", None), pos
    pos = skip_ws(flat, pos + 1)
    if pos < len(flat) and flat[pos] in "\"'":
        return quoted(flat, pos)
    if pos < len(flat) and flat[pos] == MARK:
        idx, nxt = mark_at(flat, pos)
        return ("expr", exprs[idx]), nxt
    return word_value(flat, pos)


def word_value(flat: str, pos: int) -> tuple[tuple[str, Any], int]:
    """An unquoted value (a trailing `/` before `>` is the self-closing mark, not part of it)."""
    word = _WORD.match(flat, pos)
    if word is None:
        return ("none", None), pos
    raw, end = word.group(), word.end()
    return (("lit", raw[:-1]), end - 1) if raw.endswith("/") and end < len(flat) and flat[end] == ">" else (("lit", raw), end)


def quoted(flat: str, pos: int) -> tuple[tuple[str, Any], int]:
    """A quoted value: `("lit", text)` as written, or `("none", None)` when `${...}` interpolates it."""
    quote, i, dynamic = flat[pos], pos + 1, False
    while i < len(flat) and flat[i] != quote:
        dynamic = dynamic or flat[i] == MARK
        i = past_mark(flat, i) if flat[i] == MARK else i + 1
    return (("none", None) if dynamic else ("lit", flat[pos + 1:i])), min(i + 1, len(flat))


def skip_ws(flat: str, pos: int) -> int:
    """The first index at or after `pos` that is not whitespace."""
    while pos < len(flat) and flat[pos].isspace():
        pos += 1
    return pos


def mark_at(flat: str, pos: int) -> tuple[int, int]:
    """`(index, next)` of the `\x00N\x00` mark at `pos`."""
    end = flat.find(MARK, pos + 1)
    return int(flat[pos + 1:end]), end + 1


def past_mark(flat: str, pos: int) -> int:
    """The index just past the `\x00N\x00` mark at `pos`."""
    return mark_at(flat, pos)[1]
