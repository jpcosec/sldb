"""Sections within sections (GD25): each row of a `within` section goes inside the rows of
its parent section that it names, and a row that names none stays in `orphans`.

The nested section is evaluated once, like any other, and then shared out by the join key:
`by` (a field of the row holding the parent's export id or name, or a list of them) or
`relation` (the row's outgoing edges of that type)."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from sldb.views.view_edges import row_neighbours
from sldb.views.view_rows import projected


def nest_sections(reading: Any, view: Any, sections: dict[str, dict[str, Any]]) -> None:
    """Move every `within` section's rows into its parent's rows, in place: the parent row gets
    the child section's key with its rows (in selection order), and the child section becomes
    `{within, orphans}`. Rows are shared out from each section's own rows, read before any
    moves, so a section within a nested section works at any depth."""
    own = {key: list(_rows(result)) for key, result in sections.items()}
    for section in view.sections:
        if section.within is not None:
            orphans = _share(reading, own[section.key], own[section.within.section], section.key, section.within)
            sections[section.key] = {"within": section.within.section, "orphans": orphans}


def _share(reading: Any, rows: list[dict[str, Any]], parents: list[dict[str, Any]], key: str, within: Any) -> list[dict[str, Any]]:
    """Each row into every parent it names, under `key`; the rows that name none, returned."""
    for parent in parents:
        parent[key] = []
    orphans = []
    for row in rows:
        homes = _homes(reading, row, parents, within)
        for parent in homes:
            parent[key].append(row)
        if not homes:
            orphans.append(row)
    return orphans


def _homes(reading: Any, row: dict[str, Any], parents: list[dict[str, Any]], within: Any) -> list[dict[str, Any]]:
    named = set(_parent_ids(reading, row, within))
    return [parent for parent in parents if parent["export_id"] in named or parent["name"] in named]


def _rows(result: dict[str, Any]):
    if "rows" in result:
        yield from result["rows"]
    for group in result.get("groups", []):
        yield from group["rows"]


def _parent_ids(reading: Any, row: dict[str, Any], within: Any) -> list[str]:
    if within.relation:
        edge = SimpleNamespace(relation=within.relation, direction="out", fields=[])
        return row_neighbours(reading.index, reading.project(), row, edge, reading.tracked)
    value = row["fields"].get(within.by, projected(reading.index, row["export_id"]).get(within.by))
    values = value if isinstance(value, list) else [value]
    return [str(item) for item in values if isinstance(item, str) and item]
