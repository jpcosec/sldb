"""Invariants every compiled template recipe set must hold before extraction or rendering."""

from __future__ import annotations

from typing import Any

from sldb.core.exceptions import SLDBASTError


def validate_template_recipes(recipes: list[dict[str, Any]]) -> None:
    """One canonical `rev` per field, and no adjacent section bodies without an anchor."""
    counts: dict[str, int] = {}
    for recipe in recipes:
        for marker in _extract_markers(recipe):
            if marker.is_reversible:
                counts[marker.name] = counts.get(marker.name, 0) + 1
    for name, count in counts.items():
        if count > 1:
            raise SLDBASTError(f"Multiple canonical 'rev' markers found for field '{name}'.")
    validate_section_body_boundaries(recipes)


def validate_section_body_boundaries(recipes: list[dict[str, Any]]) -> None:
    """Two section bodies with no anchor between them cannot be told apart on re-reading.

    A heading or a literal paragraph between them is the boundary the first capture stops
    at; without one, the first field comes back empty and swallows the body of the second.
    """
    previous = ""
    for recipe in recipes:
        if recipe.get("capture_mode") == "section_body":
            if previous:
                raise SLDBASTError(f"Section-body fields '{previous}' and '{recipe['props'][0]}' are adjacent in the template: put a heading or a literal paragraph between them so the first does not swallow the second on re-reading.")
            previous = str(recipe["props"][0])
        elif recipe.get("anchor"):
            previous = ""


def _extract_markers(recipe: dict[str, Any]) -> list[Any]:
    """Every marker object a recipe carries, however its handler grouped them."""
    if "props_info" in recipe:
        return recipe["props_info"]
    if "marker" in recipe:
        return [recipe["marker"]]
    return [item["marker"] for item in recipe.get("markers", [])]
