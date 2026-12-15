"""El tipo declarado de un campo JSON: si es opcional y, si es un `Literal[…]`, sus valores."""

from __future__ import annotations

import ast

from sldb.core.exceptions import SLDBModelError


def optional_type(kind: str) -> tuple[str, bool]:
    """`(X, True)` for `X | None`, `None | X` or `Optional[X]`; `(kind, False)` otherwise."""
    if kind.startswith("Optional[") and kind.endswith("]"):
        return kind[len("Optional[") : -1].strip(), True
    parts = [p.strip() for p in kind.split("|")] if not kind.startswith("Literal[") or kind.endswith("None") else [kind]
    if len(parts) == 2 and "None" in parts:
        return next(p for p in parts if p != "None"), True
    return kind, False


def literal_values(kind: str) -> list[str]:
    """The values of a `Literal[…]` type, or none."""
    if not (kind.startswith("Literal[") and kind.endswith("]")):
        return []
    try:
        values = ast.literal_eval(f"[{kind[len('Literal[') : -1]}]")
    except (ValueError, SyntaxError):
        raise SLDBModelError(f"type {kind!r} is not a Literal of strings") from None
    if not values or not all(isinstance(v, str) for v in values):
        raise SLDBModelError(f"type {kind!r} is not a Literal of strings")
    return values
