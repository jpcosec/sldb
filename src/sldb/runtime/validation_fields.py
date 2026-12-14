"""Los campos que deben hacer roundtrip al validar: los `rev` siempre, y los `optrev` si están."""

from __future__ import annotations

from typing import Any


def _markers_of(recipe: dict) -> list[Any]:
    """Todos los marcadores de una receta: el principal, los de `props_info`/`markers` y los de columna."""
    markers = recipe.get("props_info", []) + ([recipe["marker"]] if "marker" in recipe else [])
    markers.extend(item["marker"] for item in recipe.get("markers", []))
    markers.extend(cm["marker"] for cm in recipe.get("col_markers", {}).values())
    return markers


def reversible_field_names(recipes: list[dict[str, Any]]) -> set[str]:
    """The fields that must roundtrip: `rev` always, `optrev` when present.

    `render`/`py` markers are display-only and stay out. The contract for
    `optrev` ("if present, it should still extract and render symmetrically")
    is what this set enforces: validate used to collect `rev` only, so an
    `optrev` field could lose its content and still report PASS.
    """
    fields = set()
    for r in recipes:
        for m in _markers_of(r):
            if getattr(m, "is_reversible", False) or getattr(m, "is_optional", False):
                fields.add(m.name)
            elif isinstance(m, dict) and m.get("kind") in ("rev", "optrev"):
                fields.add(m.get("name"))
    return fields
