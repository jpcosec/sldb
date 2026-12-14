"""One document page of a static site export: sheet, body, embedded view and links."""

from __future__ import annotations

import json
from typing import Any, Callable

from sldb.api.views.static_site_html import embedded_json, shell
from sldb.api.views.static_site_markdown import esc
from sldb.api.views.static_site_page import StaticSitePage


def _value(value: Any) -> str:
    if isinstance(value, dict):
        return f"<pre>{esc(json.dumps(value, sort_keys=True, ensure_ascii=False))}</pre>"
    if isinstance(value, list):
        return esc(", ".join(_value(i) if not isinstance(i, dict) else json.dumps(i, sort_keys=True, ensure_ascii=False) for i in value))
    return esc(value)


def _sheet_rows(payload: dict[str, Any]) -> str:
    return "".join(f"<tr><th>{esc(k)}</th><td>{_value(payload[k])}</td></tr>" for k in sorted(payload))


def _links(title: str, links: list[tuple[str, str]], extra: Callable[[str], str] | None = None) -> str:
    """A titled link list, or "" when empty; `extra(label)` annotates each entry."""
    if not links:
        return ""
    items = "".join(f'<li><a href="{esc(u)}">{esc(l)}</a>{extra(l) if extra else ""}</li>' for l, u in links)
    return f"<h2>{esc(title)}</h2>\n<ul>{items}</ul>"


def _header_parts(page: StaticSitePage, payload: dict[str, Any], body_html: str) -> list[str]:
    parts = [
        f"<h1>{esc(page.title)}</h1>",
        f"<p>{esc(page.model)} · <code>{esc(page.export_id)}</code></p>",
        f"<table>{_sheet_rows(payload)}</table>",
    ]
    if body_html:
        parts.append(body_html)
    return parts


def _append_view(parts: list[str], page: StaticSitePage, view_result: dict[str, Any] | None) -> None:
    if view_result is not None:
        parts.append(embedded_json(view_result, page.view))


def _append_rendered(parts: list[str], rendered_html: str) -> None:
    if rendered_html:
        parts.append(f'<section data-item-renderer>{rendered_html}</section>')


def document_html(
    page: StaticSitePage,
    *,
    payload: dict[str, Any],
    body_html: str,
    view_result: dict[str, Any] | None,
    outgoing: list[tuple[str, str]],
    incoming: list[tuple[str, str]],
    incoming_field: Callable[[str], str],
    rendered_html: str = "",
) -> str:
    """One document page: sheet, rendered body, the item renderer's HTML, embedded view, both link lists."""
    parts = _header_parts(page, payload, body_html)
    _append_rendered(parts, rendered_html)
    parts.append(_links("Enlaces", outgoing))
    parts.append(_links("Enlazado desde", incoming, incoming_field))
    _append_view(parts, page, view_result)
    return shell(page.title, "\n".join(part for part in parts if part))
