"""The cover page (`index.html`) of a static site export."""

from __future__ import annotations

from typing import Any, Callable

from sldb.api.views.static_site_html import embedded_json, shell
from sldb.api.views.static_site_markdown import esc

Section = tuple[str, list[tuple[str | None, list[dict[str, Any]]]]]


def _items(rows: list[dict[str, Any]], url_of: Callable[[str], str], title_of: Callable[[str], str]) -> str:
    return "".join(
        f'<li><a href="{esc(url_of(row["export_id"]))}">{esc(title_of(row["export_id"]))}</a></li>' for row in rows
    )


def _group(group: tuple[str | None, list[dict[str, Any]]], url_of: Callable[[str], str], title_of: Callable[[str], str]) -> str:
    value, rows = group
    parts = [f"<h3>{esc(value)}</h3>"] if value is not None else []
    parts.append(f"<ul>{_items(rows, url_of, title_of)}</ul>")
    return "\n".join(parts)


def _section(section: Section, url_of: Callable[[str], str], title_of: Callable[[str], str]) -> str:
    key, groups = section
    parts = [f"<h2>{esc(key)}</h2>"]
    parts.extend(_group(group, url_of, title_of) for group in groups)
    return "\n".join(parts)


def cover_html(
    title: str,
    sections: list[Section],
    url_of: Callable[[str], str],
    title_of: Callable[[str], str],
    view_result: dict[str, Any],
) -> str:
    """The cover page: each section of the cover view (and group) as links to the pages."""
    parts = [f"<h1>{esc(title)}</h1>"]
    parts.extend(_section(section, url_of, title_of) for section in sections)
    parts.append(embedded_json(view_result, view_result.get("view", "")))
    return shell(title, "\n".join(parts))
