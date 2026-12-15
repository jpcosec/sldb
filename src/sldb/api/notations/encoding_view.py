"""Encodings en la vista resuelta: eje del documento -> propiedad, sobre el glifo base."""

from __future__ import annotations

from typing import Any

from sldb.api.notations.template_render import flatten, lookup


def field_value(payload: dict[str, Any], field: str) -> Any:
    """El valor de `field` en el payload, tambien dentro de `data` si no viene con prefijo."""
    value = lookup(payload, field)
    if value is None and "." not in field:
        value = lookup(payload.get("data") or {}, field)
    return value if value is not None else flatten(payload).get(field)


def _token(encoding: dict[str, Any], payload: dict[str, Any]) -> Any:
    """El token del `map` para el valor del documento, o None si el encoding no aplica."""
    value = field_value(payload, str(encoding.get("field") or ""))
    if value is None or isinstance(value, (dict, list)):
        return None
    mapping = encoding.get("map") or {}
    return mapping.get(str(value)) or mapping.get(str(value).lower())


def _explicit(glyph_payload: dict[str, Any], prop: str) -> bool:
    """Si el glifo ya decidio `prop`: un glifo con `where` manda; en el base, un valor no vacio."""
    if glyph_payload.get("where"):
        return True
    if prop == "stroke_style":
        return glyph_payload.get("stroke_style") not in (None, "", "solid")
    if prop == "shape":
        return False
    return bool(glyph_payload.get(prop))


def applied_encodings(glyph_payload: dict[str, Any], payload: dict[str, Any], encodings: list[dict] | None) -> dict[str, Any]:
    """`{propiedad: token}` de los encodings que aplican (sin pisar lo explicito del glifo)."""
    out: dict[str, Any] = {}
    for enc in encodings or []:
        prop = str(enc.get("property") or "")
        token = _token(enc, payload)
        if prop and token is not None and prop not in out and not _explicit(glyph_payload, prop):
            out[prop] = token
    return out
