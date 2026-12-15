"""Elements of an `html` tagged template (htm): the opening tags of `html`<button onClick=${fn}>``
read as JSX elements, `${...}` as the attribute expression node itself, with the original line.
`htm_elements(call, src)` gives `{name, line, attrs}` per opening tag in source order (closing
tags give nothing; `attrs` are read by `ts_htm_attrs`). A call is htm when its function is the
identifier `html` and its argument is a template string; anything else gives no elements.
"""

from __future__ import annotations

import re
from typing import Any

from sldb.code.readers import text
from sldb.code.ts_htm_attrs import MARK, attrs_of

_NAME = re.compile(r"[A-Za-z][\w.:-]*")


def htm_template(node: Any, src: bytes) -> Any:
    """The template string of an `html` tagged template, or None for any other node."""
    fn = node.child_by_field_name("function") if node.type == "call_expression" else None
    args = node.child_by_field_name("arguments")
    return args if fn is not None and fn.type == "identifier" and text(fn, src) == "html" and args is not None and args.type == "template_string" else None


def is_htm_call(node: Any, src: bytes) -> bool:
    """Whether `node` is an `html` tagged template."""
    return htm_template(node, src) is not None


def htm_elements(node: Any, src: bytes) -> list[dict[str, Any]]:
    """`{name, line, attrs}` of each opening tag of an `html` template, in source order."""
    tmpl = htm_template(node, src)
    if tmpl is None:
        return []
    flat, exprs, lines = _flat(tmpl, src)
    out, i = [], 0
    while (j := flat.find("<", i)) >= 0:
        element, i = _tag_at(flat, j, exprs, lines)
        if element is not None:
            out.append(element)
    return out


def _flat(tmpl: Any, src: bytes) -> tuple[str, list[Any], list[int]]:
    """The template as text with each `${expr}` replaced by a `\x00N\x00` mark, its exprs and per-char line."""
    parts, lines, exprs = [], [], []
    for child in tmpl.named_children:
        if child.type == "string_fragment":
            _append_text(parts, lines, child, src)
        elif child.type == "template_substitution" and child.named_children:
            exprs.append(child.named_children[0])
            mark = f"{MARK}{len(exprs) - 1}{MARK}"
            parts.append(mark)
            lines.extend([child.start_point[0] + 1] * len(mark))
    return "".join(parts), exprs, lines


def _append_text(parts: list[str], lines: list[int], node: Any, src: bytes) -> None:
    """Append a string fragment and the original line of each of its characters."""
    line = node.start_point[0] + 1
    for ch in text(node, src):
        parts.append(ch)
        lines.append(line)
        line += ch == "\n"


def _tag_at(flat: str, j: int, exprs: list[Any], lines: list[int]) -> tuple[dict[str, Any] | None, int]:
    """The element whose `<` is at `j` (or None for a closing/comment/dynamic tag) and where to resume."""
    if flat.startswith("<!--", j):
        return None, _past(flat, "-->", j + 4)
    if flat[j + 1:j + 2] in ("/", "!", "?", MARK):
        return None, _past(flat, ">", j + 1)
    m = _NAME.match(flat, j + 1)
    if m is None:
        return None, j + 1
    attrs, nxt = attrs_of(flat, m.end(), exprs)
    return {"name": m.group(), "line": lines[j], "attrs": attrs}, nxt


def _past(flat: str, needle: str, start: int) -> int:
    """The index just past the next `needle`, or the end of the text."""
    at = flat.find(needle, start)
    return len(flat) if at < 0 else at + len(needle)
