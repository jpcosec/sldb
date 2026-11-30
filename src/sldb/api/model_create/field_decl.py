"""One field of a model declared in JSON: `{name, type, description, required?, default?,
enum?}` with the types sldb's schema already describes — `str`, `int`, `float`, `bool`,
`list[str]`, `Literal[…]` (or any of them with `enum`), each also optional as `X | None`
or `Optional[X]`. What it becomes in the generated
module.
"""

from __future__ import annotations

import ast
import json
import keyword
from dataclasses import dataclass
from typing import Any

from sldb.core.exceptions import SLDBModelError

TYPES = ("str", "int", "float", "bool", "list[str]")
EMPTY: dict[str, Any] = {
    "str": "",
    "int": 0,
    "float": 0.0,
    "bool": False,
    "list[str]": [],
}


@dataclass(frozen=True)
class FieldDecl:
    """A declared field, checked: an identifier, a known type, a description."""

    name: str
    type: str
    description: str
    required: bool = True
    default: Any = None
    enum: tuple[str, ...] = ()
    nullable: bool = False

    @staticmethod
    def of(raw: Any) -> "FieldDecl":
        """SLDBModelError when the declaration does not make a field."""
        name = _name(raw)
        kind, nullable = _optional(str(raw.get("type") or "str").strip())
        enum = tuple(map(str, raw.get("enum") or _literal(kind)))
        if not enum and kind not in TYPES:
            raise SLDBModelError(f"field {name}: type {kind!r} is not one of {list(TYPES)}, nor one of them `| None`")
        if not str(raw.get("description") or "").strip():
            raise SLDBModelError(f"field {name} needs a description")
        default = raw.get("default")
        required = raw.get("required", "default" not in raw)  # a `default` key, even null, makes it optional
        return FieldDecl(name, kind, raw["description"], bool(required), default, enum, nullable)

    @property
    def annotation(self) -> str:
        base = f"Literal[{', '.join(map(repr, self.enum))}]" if self.enum else self.type
        return f"{base} | None" if self.nullable else base

    @property
    def empty(self) -> Any:
        """The default of an optional field: the one given, else None for a `| None` type, else
        its type's empty value."""
        if self.default is not None or self.nullable:
            return self.default
        return self.enum[0] if self.enum else EMPTY[self.type]

    def source(self) -> str:
        """The field's line in the class body."""
        described = f"description={self.description!r}"
        default = "" if self.required else f"default={self.empty!r}, "
        return f"    {self.name}: {self.annotation} = Field({default}{described})"

    def default_json(self) -> str | None:
        """The default as sldb's draft edit takes it (JSON text), None when required."""
        return None if self.required else json.dumps(self.empty)


def _name(raw: Any) -> str:
    """The declared field's name: a public identifier."""
    if not isinstance(raw, dict) or not isinstance(raw.get("name"), str):
        raise SLDBModelError(f"a field is {{name, type, description, …}}, not {raw!r}")
    name = raw["name"]
    if not name.isidentifier() or keyword.iskeyword(name) or name.startswith("_"):
        raise SLDBModelError(f"field name {name!r} is not an identifier")
    return name


def _optional(kind: str) -> tuple[str, bool]:
    """`(X, True)` for `X | None`, `None | X` or `Optional[X]`; `(kind, False)` otherwise."""
    if kind.startswith("Optional[") and kind.endswith("]"):
        return kind[len("Optional[") : -1].strip(), True
    parts = [p.strip() for p in kind.split("|")] if not kind.startswith("Literal[") or kind.endswith("None") else [kind]
    if len(parts) == 2 and "None" in parts:
        return next(p for p in parts if p != "None"), True
    return kind, False


def _literal(kind: str) -> list[str]:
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
