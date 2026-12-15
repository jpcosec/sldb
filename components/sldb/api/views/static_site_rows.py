"""Rows and sections of a composed view result, for the static site export."""

from __future__ import annotations

from typing import Any

from sldb.api.views.static_site_cover import Section


def rows_of(result: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for section in result["sections"].values():
        if "groups" in section:
            for group in section["groups"]:
                rows.extend(group["rows"])
        else:
            rows.extend(section["rows"])
    return rows


def distinct_rows(result: dict[str, Any]) -> list[dict[str, Any]]:
    """Every distinct document row of a view result, in first-seen order."""
    seen: set[str] = set()
    documents: list[dict[str, Any]] = []
    for row in rows_of(result):
        if row["export_id"] not in seen:
            seen.add(row["export_id"]); documents.append(row)
    return documents


def cover_sections(result: dict[str, Any]) -> list[Section]:
    sections: list[Section] = []
    for key, section in result["sections"].items():
        if "groups" in section:
            groups = [(str(g["value"]) if g["value"] is not None else None, g["rows"]) for g in section["groups"]]
        else:
            groups = [(None, section["rows"])]
        sections.append((key, groups))
    return sections
