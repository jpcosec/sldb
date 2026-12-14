"""Outgoing and incoming links between the pages of a static site export."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.edges.referrers import referrers
from sldb.api.views.static_site_page import StaticSitePage
from sldb.core.exceptions import AmbiguousSelectionError, SLDBDocumentTargetError, SLDBValidationError


def _incoming_fields(exported: list[Any], titles: dict[str, str]) -> dict[str, str]:
    return {titles.get(r.source, r.source): f" · {r.field}" for r in exported if r.field}


def _incoming_links(exported: list[Any], urls: dict[str, str], titles: dict[str, str]) -> list[tuple[str, str]]:
    return [(titles.get(r.source, r.source), urls[r.source]) for r in exported]


def incoming_links(store_path: Path, pythonpath: str | None, page: StaticSitePage, urls: dict[str, str], titles: dict[str, str]) -> tuple[list[tuple[str, str]], dict[str, str]]:
    """The exported referrers of a page and, per referring label, the field it references through."""
    try:
        found = referrers(store_path, page.export_id, pythonpath)
    except (AmbiguousSelectionError, SLDBDocumentTargetError, SLDBValidationError):
        return [], {}
    exported = [ref for ref in found if ref.source in urls]
    return _incoming_links(exported, urls, titles), _incoming_fields(exported, titles)


def _visit(value: Any, by_ref: dict[str, str], own: str, seen: set[str], links: list[tuple[str, str]]) -> None:
    if isinstance(value, str):
        if value in by_ref and value not in seen and by_ref[value] != by_ref.get(own, ""):
            seen.add(value); links.append((value, by_ref[value]))
    elif isinstance(value, dict):
        for item in value.values():
            _visit(item, by_ref, own, seen, links)
    elif isinstance(value, list):
        for item in value:
            _visit(item, by_ref, own, seen, links)


def outgoing_links(payload: Any, by_ref: dict[str, str], own: str) -> list[tuple[str, str]]:
    """The exported documents a payload references, in first-seen order, without itself."""
    links: list[tuple[str, str]] = []
    _visit(payload, by_ref, own, set(), links)
    return links
