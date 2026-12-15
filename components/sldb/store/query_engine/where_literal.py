"""String literals of the `--where` grammar: their pattern, their value, and how to write one.

`split_outside_literals` cuts an expression where a separator appears outside every literal,
so a quoted `" and "` or `"{x}"` is never mistaken for grammar.
"""

from __future__ import annotations

import datetime
import re
from decimal import Decimal
from typing import Any

from sldb.core.rules_language.predicate_tokens import unquote  # noqa: F401

# '"', then non-quote/non-backslash chars or a backslash escaping any char, then '"'.
# The value unquotes \" -> " and \\ -> \.
LITERAL = r'"(?:[^"\\]|\\.)*"'
LITERAL_NONEMPTY = r'("(?:[^"\\]|\\.)+")'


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
    plain = _plain_text(value)
    if plain is not None:
        return plain
    if isinstance(value, (int, Decimal, float)):
        return _numeric_text(value)
    raise TypeError(f"cannot write {type(value).__name__} into braces")


def _plain_text(value: Any) -> str | None:
    """Booleans, strings and dates as brace text; None for anything else."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return value
    if isinstance(value, (datetime.datetime, datetime.date)):
        return value.isoformat()
    return None


def _numeric_text(value: int | Decimal | float) -> str:
    """An int or `Decimal` without exponent (a non-finite `Decimal` is `ValueError`),
    or a `float` by its shortest `repr`, expanded when it carries an exponent."""
    if isinstance(value, int):
        return str(value)
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError(f"cannot write {value} into braces")
        return format(value, "f")
    text = repr(value)
    return format(Decimal(text), "f") if "e" in text else text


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
