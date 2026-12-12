"""String literals of the `--where` grammar: their pattern, their value, and how to write one.

`split_outside_literals` cuts an expression where a separator appears outside every literal,
so a quoted `" and "` or `"{x}"` is never mistaken for grammar.
"""

from __future__ import annotations

import datetime
import re
from decimal import Decimal
from typing import Any

# '"', then non-quote/non-backslash chars or a backslash escaping any char, then '"'.
# The value unquotes \" -> " and \\ -> \.
LITERAL = r'"(?:[^"\\]|\\.)*"'
LITERAL_NONEMPTY = r'("(?:[^"\\]|\\.)+")'


def unquote(raw: str) -> str:
    """The literal's value: the quotes off, the two escapes resolved; any other backslash survives verbatim."""
    body, out, i = raw[1:-1], [], 0
    while i < len(body):
        if body[i] == "\\" and i + 1 < len(body) and body[i + 1] in ('"', "\\"):
            out.append(body[i + 1])
            i += 2
        else:
            out.append(body[i])
            i += 1
    return "".join(out)


def quote(value: str) -> str:
    """The literal whose value is `value` (the inverse of `unquote`)."""
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def split_outside_literals(text: str, separator: str) -> list[str]:
    """`text` cut at every match of the `separator` regex that is not inside a literal."""
    parts, last = [], 0
    for m in re.finditer(f"({LITERAL})|{separator}", text):
        if m.group(1) is None:
            parts.append(text[last:m.start()])
            last = m.end()
    return parts + [text[last:]]


def brace_text(value: Any) -> str:
    """`value` as the text a `{field}` placeholder is filled with.

    Un exponente nunca: enteros y `Decimal` sin exponente, `float` con su `repr`
    más corto (expandido si trae exponente), booleanos `true`/`false`, fechas y
    datetimes en ISO 8601 y cadenas tal cual. Un `Decimal` no finito es
    `ValueError`; cualquier otro tipo, `TypeError`.
    """
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return value
    if isinstance(value, datetime.datetime):
        return value.isoformat()
    if isinstance(value, datetime.date):
        return value.isoformat()
    if isinstance(value, int):
        return str(value)
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError(f"cannot write {value} into braces")
        return format(value, "f")
    if isinstance(value, float):
        text = repr(value)
        return format(Decimal(text), "f") if "e" in text else text
    raise TypeError(f"cannot write {type(value).__name__} into braces")


def scalar_literal(value: Any) -> str | None:
    """`value` written in the grammar: a quoted string or a number; None for anything else.

    Los escalares numéricos y los booleanos se escriben con `brace_text`; los
    demás tipos que `brace_text` acepta (fechas, `Decimal`) siguen sin literal.
    """
    if isinstance(value, str):
        return quote(value)
    if isinstance(value, (bool, int, float)):
        return brace_text(value)
    return None
