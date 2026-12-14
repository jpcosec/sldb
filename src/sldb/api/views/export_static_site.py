"""`sldb.api.export_static_site(store, output, cover_view=..., page_views=...)`: a composed
view as a static HTML site (the static reader mode of the editor contract).

The cover view is evaluated once; every distinct document its sections name gets one page,
linked from the cover (`index.html`). A document's page is resolved by its page view: a
view declaring exactly one parameter, run with that parameter set to the document name
(the caller names which view serves which model, or they are discovered as every view
besides the cover with one required parameter). The page carries the document's sheet and
rendered Markdown body, the page view's result embedded as JSON, the exported documents
its payload references and the exported referrers that reference it (`referrers`), plus a
static `search-index.json` with `search.html` over it. No timestamps, paths or randomness
enter the files: regenerating an unchanged store gives the same bytes, and pages a previous
export listed in `manifest.json` that this one no longer generates are removed.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

from sldb.api.documents.document_render import extract_document_payload, render_document_markdown
from sldb.api.edges.referrers import referrers
from sldb.api.stores.open_store import open_store
from sldb.api.views.list_views import list_views
from sldb.api.views.run_view import run_view
from sldb.api.views.static_site_html import cover_html, document_html, markdown_to_html, search_html, slug
from sldb.api.views.static_site_report import StaticSitePage, StaticSiteReport
from sldb.core.exceptions import AmbiguousSelectionError, SLDBDocumentTargetError, SLDBValidationError

PageViews = Mapping[str, str] | Iterable[str] | None


def export_static_site(
    store: str | Path | None,
    output: str | Path,
    *,
    cover_view: str,
    page_views: PageViews = None,
    pythonpath: str | None = None,
) -> StaticSiteReport:
    """Export the composition `cover_view` of `store` to a static HTML site in `output`.

    Args:
        store: The store to read (path, alias, or None to discover it).
        output: Directory of the site; created when missing, pages of a previous export
            that this one no longer generates are removed from it.
        cover_view: The composed view whose documents become the site: `index.html` links
            one page per distinct document of its sections, in cover order.
        page_views: Which view resolves each document's page: a `{model: view}` mapping, an
            iterable of view names tried in order, or None to discover every view besides
            the cover declaring exactly one required parameter. A page view must declare
            exactly one parameter; it is run with it set to the document's name.
        pythonpath: Where the store's models are imported from, as in the other readings.

    Returns:
        A `StaticSiteReport` with the cover, one page per document and every file written.

    Raises:
        SLDBDocumentTargetError: `cover_view` (or a named page view) is not a view of the store.
        SLDBValidationError: A page view declares other than exactly one parameter, or two
            documents would be written to the same page file.
    """
    store_path = open_store(store, mode="readonly").store_path
    out = Path(output)
    catalog = {view["name"]: view for view in list_views(store_path)}
    if cover_view not in catalog:
        raise SLDBDocumentTargetError(f"Unknown view: {cover_view!r}")
    cover = run_view(store_path, cover_view)
    by_model, candidates = _page_views(page_views, catalog, cover_view)

    documents: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in _rows_of(cover):
        if row["export_id"] not in seen:
            seen.add(row["export_id"])
            documents.append(row)

    taken: dict[str, str] = {}
    resolved = [
        _page(store_path, pythonpath, row, _slug_of(row, taken), by_model, candidates, catalog)
        for row in documents
    ]
    pages = [page for page, _result in resolved]
    view_results = [result for _page_, result in resolved]
    urls = {page.export_id: page.url for page in pages}
    titles = {page.export_id: page.title for page in pages}
    by_ref = {**urls, **{f"{p.model}/{p.name}": p.url for p in pages}}

    files: dict[str, str] = {
        "index.html": cover_html(
            catalog[cover_view].get("title") or cover_view,
            _cover_sections(cover),
            urls.__getitem__,
            lambda export_id: titles.get(export_id, export_id),
            cover,
        ),
        "search.html": search_html(),
        "search-index.json": _search_index(pages, store_path, pythonpath),
    }
    for page, view_result in zip(pages, view_results):
        ref = _runtime_ref(page)
        payload = extract_document_payload(store_path, pythonpath, ref)
        try:
            markdown = render_document_markdown(store_path, pythonpath, ref)
        except Exception:  # a document whose template does not render keeps its sheet as the page
            markdown = ""
        incoming, fields = _incoming(store_path, pythonpath, page, urls, titles)
        files[page.url] = document_html(
            title=page.title,
            export_id=page.export_id,
            model=page.model,
            payload=payload,
            body_html=markdown_to_html(markdown),
            view_name=page.view,
            view_result=view_result,
            outgoing=_outgoing(payload, by_ref, page.export_id),
            incoming=incoming,
            incoming_field=lambda label, _fields=fields: _fields.get(label, ""),
        )
    files["manifest.json"] = json.dumps({"files": sorted([*files, "manifest.json"])}, sort_keys=True) + "\n"

    _remove_stale(out, set(files))
    out.mkdir(parents=True, exist_ok=True)
    for relative, content in files.items():
        (out / relative).write_text(content, encoding="utf-8")
    return StaticSiteReport(
        output=str(output),
        cover=cover_view,
        pages=pages,
        files=sorted(files),
    )


def _runtime_ref(doc: Any) -> str:
    """The `Model/name` ref the runtime readings take (behind `alias:` for a linked document)."""
    get = (lambda key: doc[key]) if isinstance(doc, Mapping) else (lambda key: getattr(doc, key))
    export_id, model, name = get("export_id"), get("model"), get("name")
    if export_id.startswith(f"{model}:"):
        return f"{model}/{name}"
    alias = export_id.split(":", 1)[0]
    return f"{alias}:{model}/{name}"


def _page_views(
    page_views: PageViews, catalog: dict[str, dict[str, Any]], cover_view: str
) -> tuple[dict[str, str], list[str]]:
    if isinstance(page_views, Mapping):
        for view in page_views.values():
            _param_of(view, catalog)
        return dict(page_views), []
    if page_views is None:
        names = [
            name
            for name in sorted(catalog)
            if name != cover_view
            and len(catalog[name]["params"]) == 1
            and catalog[name]["params"][0].get("required")
        ]
    else:
        names = list(dict.fromkeys(page_views))
    for view in names:
        _param_of(view, catalog)
    return {}, names


def _param_of(view: str, catalog: dict[str, dict[str, Any]]) -> str:
    if view not in catalog:
        raise SLDBDocumentTargetError(f"Unknown view: {view!r}")
    params = catalog[view]["params"]
    if len(params) != 1:
        raise SLDBValidationError(
            f"page view {view!r} must declare exactly one parameter (it receives the document name); declares {len(params)}"
        )
    return params[0]["name"]


def _slug_of(row: dict[str, Any], taken: dict[str, str]) -> str:
    url = slug(row["model"], row["name"])
    if taken.setdefault(url, row["export_id"]) != row["export_id"]:
        raise SLDBValidationError(f"documents {taken[url]!r} and {row['export_id']!r} would write the same page {url!r}")
    return url


def _page(
    store_path: Path,
    pythonpath: str | None,
    row: dict[str, Any],
    url: str,
    by_model: dict[str, str],
    candidates: list[str],
    catalog: dict[str, dict[str, Any]],
) -> tuple[StaticSitePage, dict[str, Any] | None]:
    payload = extract_document_payload(store_path, pythonpath, _runtime_ref(row))
    title = payload.get("title") if isinstance(payload.get("title"), str) and payload["title"].strip() else row["name"]
    view, result = _resolve_page_view(store_path, row, by_model.get(row["model"]), candidates, catalog)
    return StaticSitePage(
        export_id=row["export_id"], model=row["model"], name=row["name"], title=title, url=url, view=view
    ), result


def _resolve_page_view(
    store_path: Path,
    row: dict[str, Any],
    for_model: str | None,
    candidates: list[str],
    catalog: dict[str, dict[str, Any]],
) -> tuple[str, dict[str, Any] | None]:
    for view in ([for_model] if for_model else candidates):
        if view is None:
            continue
        try:
            result = run_view(store_path, view, {_param_of(view, catalog): row["name"]})
        except (AmbiguousSelectionError, SLDBDocumentTargetError, SLDBValidationError):
            continue
        if any(found["export_id"] == row["export_id"] for found in _rows_of(result)):
            return view, result
    return "", None


def _incoming(
    store_path: Path, pythonpath: str | None, page: StaticSitePage, urls: dict[str, str], titles: dict[str, str]
) -> tuple[list[tuple[str, str]], dict[str, str]]:
    """The exported referrers of a page and, per referring label, the field it references through."""
    try:
        found = referrers(store_path, page.export_id, pythonpath)
    except (AmbiguousSelectionError, SLDBDocumentTargetError, SLDBValidationError):
        return [], {}
    links = [
        (titles.get(ref.source, ref.source), urls[ref.source])
        for ref in found
        if ref.source in urls
    ]
    fields = {
        titles.get(ref.source, ref.source): f" · {ref.field}"
        for ref in found
        if ref.source in urls and ref.field
    }
    return links, fields


def _outgoing(payload: Any, by_ref: dict[str, str], own: str) -> list[tuple[str, str]]:
    links: list[tuple[str, str]] = []
    seen: set[str] = set()

    def visit(value: Any) -> None:
        if isinstance(value, str) and value in by_ref and value not in seen and by_ref[value] != by_ref.get(own, ""):
            seen.add(value)
            links.append((value, by_ref[value]))
        elif isinstance(value, dict):
            for item in value.values():
                visit(item)
        elif isinstance(value, list):
            for item in value:
                visit(item)

    visit(payload)
    return links


def _rows_of(result: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for section in result["sections"].values():
        if "groups" in section:
            for group in section["groups"]:
                rows.extend(group["rows"])
        else:
            rows.extend(section["rows"])
    return rows


def _cover_sections(result: dict[str, Any]) -> list[tuple[str, list[tuple[str | None, list[dict[str, Any]]]]]]:
    sections = []
    for key, section in result["sections"].items():
        if "groups" in section:
            groups = [(str(group["value"]) if group["value"] is not None else None, group["rows"]) for group in section["groups"]]
        else:
            groups = [(None, section["rows"])]
        sections.append((key, groups))
    return sections


def _search_index(pages: list[StaticSitePage], store_path: Path, pythonpath: str | None) -> str:
    entries = []
    for page in pages:
        payload = extract_document_payload(store_path, pythonpath, _runtime_ref(page))
        text = " ".join(
            [page.title, page.name, page.model, page.export_id]
            + [str(value) for value in payload.values() if isinstance(value, (str, int, float, bool))]
        )
        entries.append(
            {"export_id": page.export_id, "model": page.model, "name": page.name,
             "title": page.title, "url": page.url, "text": text}
        )
    return json.dumps(entries, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


def _remove_stale(out: Path, generated: set[str]) -> None:
    manifest = out / "manifest.json"
    if not manifest.is_file():
        return
    try:
        previous = json.loads(manifest.read_text(encoding="utf-8"))["files"]
    except (OSError, ValueError, KeyError, TypeError):
        return
    root = out.resolve()
    for relative in previous:
        if relative in generated or relative == "manifest.json":
            continue
        target = (out / str(relative)).resolve()
        if target.is_relative_to(root) and target.suffix in (".html", ".json") and target.is_file():
            target.unlink()
