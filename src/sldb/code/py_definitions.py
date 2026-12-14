"""Las definiciones que un módulo Python captura y cómo se cualifica cada una dentro de su dueña."""

from __future__ import annotations

from typing import Any

from sldb.code.facts import key_of
from sldb.code.readers import field_text
from sldb.code.runtime import runtime

QUERY = "(class_definition) @class (function_definition) @function"
_TRANSPARENT = {"block", "decorated_definition"}


def analyze_definitions(rootn: Any, src: bytes) -> tuple[list, dict, dict, dict]:
    """The captured definitions in source order, the owner of each and their qualified names."""
    captured = captures(rootn)
    items = sorted(captured.values(), key=lambda cn: (cn[1].start_byte, -cn[1].end_byte))
    owners = {key_of(n): owner_of(n, captured) for _, n in items}
    return items, owners, qualified_names(items, owners, captured, src), captured


def captures(rootn: Any) -> dict[tuple, tuple[str, Any]]:
    """Las definiciones capturadas de `rootn`, indexadas por su clave (`key_of`)."""
    ts, language = runtime()
    captured = {}
    for cap, nodes in ts.QueryCursor(ts.Query(language, QUERY)).captures(rootn).items():
        for n in nodes:
            captured[key_of(n)] = (cap, n)
    return captured


def owner_of(n: Any, captured: dict) -> Any:
    """`"root"`, the key of the owning definition, or None when something else sits between."""
    p = n.parent
    while p is not None and p.type in _TRANSPARENT:
        p = p.parent
    if p is None:
        return None
    return "root" if p.type == "module" else (key_of(p) if key_of(p) in captured else None)


def qualified_names(items: list, owners: dict, captured: dict, src: bytes) -> dict[tuple, str | None]:
    """El nombre cualificado de cada definición capturada, o None cuando no se puede cualificar."""
    qual: dict[tuple, str | None] = {}
    for _cap, n in items:
        resolve(key_of(n), owners, captured, src, qual)
    return qual


def resolve(k: tuple, owners: dict, captured: dict, src: bytes, qual: dict) -> str | None:
    """El nombre cualificado de la clave `k`, resolviendo antes el de su dueña."""
    if k in qual:
        return qual[k]
    o, name = owners.get(k), field_text(captured[k][1], src, "name")
    parent = None if o in (None, "root") else resolve(o, owners, captured, src, qual)
    qual[k] = None if o is None or name is None or (o != "root" and parent is None) else (name if o == "root" else f"{parent}.{name}")
    return qual[k]
