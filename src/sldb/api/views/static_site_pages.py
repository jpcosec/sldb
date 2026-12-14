"""Which page view resolves each document of a static site export, and its page."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from sldb.api.documents.document_render import extract_document_payload
from sldb.api.views.list_views import list_views
from sldb.api.views.run_view import run_view
from sldb.api.views.static_site_markdown import slug
from sldb.api.views.static_site_page import StaticSitePage
from sldb.api.views.static_site_composition import composition_cover
from sldb.api.views.static_site_rows import distinct_rows, rows_of
from sldb.core.exceptions import AmbiguousSelectionError, SLDBDocumentTargetError, SLDBValidationError

PageViews = Mapping[str, str] | Iterable[str] | None


def runtime_ref(doc: Any) -> str:
    """The `Model/name` ref the runtime readings take (behind `alias:` for a linked document)."""
    get = (lambda key: doc[key]) if isinstance(doc, Mapping) else (lambda key: getattr(doc, key))
    export_id, model, name = get("export_id"), get("model"), get("name")
    if export_id.startswith(f"{model}:"):
        return f"{model}/{name}"
    return f"{export_id.split(':', 1)[0]}:{model}/{name}"


def param_of(view: str, catalog: dict[str, dict[str, Any]]) -> str:
    if view not in catalog:
        raise SLDBDocumentTargetError(f"Unknown view: {view!r}")
    params = catalog[view]["params"]
    if len(params) != 1:
        raise SLDBValidationError(f"page view {view!r} must declare exactly one parameter (it receives the document name); declares {len(params)}")
    return params[0]["name"]


def load_cover(store_path: Path, cover_view: str, pythonpath: str | None = None, *, is_document: bool = False) -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    """The cover named `cover_view`: a ViewDoc evaluated, or (when it is not a view, or `is_document`) a composition document."""
    catalog = {view["name"]: view for view in list_views(store_path)}
    if is_document or cover_view not in catalog:
        return catalog, composition_cover(store_path, pythonpath, cover_view)
    return catalog, run_view(store_path, cover_view)


def _discovered(catalog: dict[str, dict[str, Any]], cover_view: str) -> list[str]:
    return [
        name for name in sorted(catalog)
        if name != cover_view and len(catalog[name]["params"]) == 1 and catalog[name]["params"][0].get("required")
    ]


def page_view_choices(page_views: PageViews, catalog: dict[str, dict[str, Any]], cover_view: str) -> tuple[dict[str, str], list[str]]:
    """The `{model: view}` map or the candidate views in order, each validated to one parameter."""
    if isinstance(page_views, Mapping):
        for view in page_views.values():
            param_of(view, catalog)
        return dict(page_views), []
    names = _discovered(catalog, cover_view) if page_views is None else list(dict.fromkeys(page_views))
    for view in names:
        param_of(view, catalog)
    return {}, names


def slug_of(row: dict[str, Any], taken: dict[str, str]) -> str:
    url = slug(row["model"], row["name"])
    if taken.setdefault(url, row["export_id"]) != row["export_id"]:
        raise SLDBValidationError(f"documents {taken[url]!r} and {row['export_id']!r} would write the same page {url!r}")
    return url


def _try_view(store_path: Path, row: dict[str, Any], view: str, catalog: dict[str, dict[str, Any]]) -> dict[str, Any] | None:
    try:
        result = run_view(store_path, view, {param_of(view, catalog): row["name"]})
    except (AmbiguousSelectionError, SLDBDocumentTargetError, SLDBValidationError):
        return None
    return result if any(f["export_id"] == row["export_id"] for f in rows_of(result)) else None


def _resolve_page_view(store_path: Path, row: dict[str, Any], chosen: str | None, candidates: list[str], catalog: dict[str, dict[str, Any]]) -> tuple[str, dict[str, Any] | None]:
    for view in ([chosen] if chosen else candidates):
        if view and (result := _try_view(store_path, row, view, catalog)) is not None:
            return view, result
    return "", None


def make_page(store_path: Path, pythonpath: str | None, row: dict[str, Any], url: str, by_model: dict[str, str], candidates: list[str], catalog: dict[str, dict[str, Any]]) -> tuple[StaticSitePage, dict[str, Any] | None]:
    payload = extract_document_payload(store_path, pythonpath, runtime_ref(row))
    title = payload.get("title") if isinstance(payload.get("title"), str) and payload["title"].strip() else row["name"]
    view, result = _resolve_page_view(store_path, row, by_model.get(row["model"]), candidates, catalog)
    page = StaticSitePage(export_id=row["export_id"], model=row["model"], name=row["name"], title=title, url=url, view=view)
    return page, result


def resolve_pages(store_path: Path, pythonpath: str | None, cover: dict[str, Any], by_model: dict[str, str], candidates: list[str], catalog: dict[str, dict[str, Any]]) -> tuple[list[StaticSitePage], list[dict[str, Any] | None]]:
    taken: dict[str, str] = {}
    resolved = [make_page(store_path, pythonpath, row, slug_of(row, taken), by_model, candidates, catalog) for row in distinct_rows(cover)]
    return [p for p, _r in resolved], [r for _p, r in resolved]
