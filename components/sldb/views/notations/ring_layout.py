"""Layout de anillos resuelto: cada entrada de `ring_order` es un anillo; una lista, sectores."""

from __future__ import annotations

from typing import Any

from sldb.views.notations.encoding_view import field_value


def _entries(layout: dict[str, Any]) -> list[list[Any]]:
    """`ring_order` normalizado a una lista de anillos, cada uno una lista de valores."""
    return [list(e) if isinstance(e, list) else [e] for e in layout.get("ring_order") or []]


def ring_assignment(layout: dict[str, Any], value: Any) -> dict[str, Any] | None:
    """`{ring, sector, value}` de un valor del campo de anillo, o None si no esta en `ring_order`."""
    for ring, values in enumerate(_entries(layout)):
        for sector, candidate in enumerate(values):
            if str(candidate) == str(value):
                return {"ring": ring, "sector": sector, "value": candidate}
    return None


def resolved_layout(layout: dict[str, Any] | None) -> dict[str, Any]:
    """El layout con `rings` explicito: indice de anillo y sector de cada valor declarado."""
    out = dict(layout or {})
    if out.get("ring_order") is None:
        return out
    out["rings"] = [
        {"ring": i, "values": values, "sectors": [{"value": v, "sector": j, "ring": i} for j, v in enumerate(values)]}
        for i, values in enumerate(_entries(out))
    ]
    return out


def apply_rings(nodes: list[dict], payloads: list[dict], layout: dict[str, Any]) -> None:
    """Marca cada nodo con su `ring` y `sector` segun `ring_field`, cuando el layout los declara."""
    field = layout.get("ring_field")
    if not field or not layout.get("ring_order"):
        return
    for node, payload in zip(nodes, payloads):
        found = ring_assignment(layout, field_value(payload, str(field)))
        if found:
            node["ring"], node["sector"] = found["ring"], found["sector"]
