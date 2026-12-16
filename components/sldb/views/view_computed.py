"""The computed fields and declared list orders a section adds to its rows (GD25).

Both read only the row's payload: the index projection, plus the complete payload when the
section already loaded it for a field the projection lacks."""

from __future__ import annotations

from typing import Any

from sldb.stores.where_matches import where_matches


def computed_fields(source: dict[str, Any], computed: list[Any]) -> dict[str, Any]:
    """`{name: value}` of each computed field over `source`, the row's payload."""
    return {field.name: _tag_value(source, field.tag_prefix) if field.tag_prefix else where_matches(field.expr, source) for field in computed}


def ordered_fields(fields: dict[str, Any], orders: list[Any]) -> dict[str, Any]:
    """`fields` with each ordered list sorted: the declared values first, in their order, then
    the others sorted by their text; a field that is not a list stays as it is."""
    result = dict(fields)
    for order in orders:
        value = result.get(order.field)
        if isinstance(value, list):
            rank = {item: position for position, item in enumerate(order.order)}
            result[order.field] = sorted(value, key=lambda item: (0, rank[str(item)], "") if str(item) in rank else (1, 0, str(item)))
    return result


def _tag_value(source: dict[str, Any], prefix: str) -> str | None:
    for tag in source.get("tags") or []:
        if isinstance(tag, str) and tag.startswith(prefix):
            return tag[len(prefix):]
    return None


def add_declared(row: dict[str, Any], section: Any, source: dict[str, Any]) -> None:
    """The section's computed fields and list orders, applied to one row's `fields`."""
    if section.computed:
        row["fields"].update(computed_fields(source, section.computed))
    if section.order:
        row["fields"] = ordered_fields(row["fields"], section.order)
