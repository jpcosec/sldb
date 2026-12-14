"""`sldb.api.export_static_site(store, output, cover_view=..., page_views=...)`: a composed
view as a static HTML site (the static reader mode of the editor contract).

The cover is evaluated once; every distinct document its sections name gets one page, linked
from the cover (`index.html`). The cover may be a ViewDoc (`cover_view`) or a composition
document (`cover_document`, or a `cover_view` naming one): a document whose payload has
`categories` with their items; the categories are the index sections and each item's document
gets its page, so the catalogue is not declared twice. A document's page is resolved by its
page view: a view declaring exactly one parameter, run with that parameter set to the document
name (the caller names which view serves which model, or they are discovered as every view
besides the cover with one required parameter). The page carries the document's sheet and
rendered Markdown body, the page view's result embedded as JSON, the exported documents
its payload references and the exported referrers that reference it (`referrers`), plus a
static `search-index.json` with `search.html` over it. When the caller passes `item_renderer`,
each page also embeds that callable's HTML/SVG for its document, verbatim; without one the
page is the sheet and JSON as before. No timestamps, paths or randomness enter the files:
regenerating an unchanged store gives the same bytes, and pages a previous export listed in
`manifest.json` that this one no longer generates are removed.
"""

from __future__ import annotations

from pathlib import Path

from sldb.api.stores.open_store import open_store
from sldb.api.views.static_site_files import build_files
from sldb.api.views.static_site_item_document import ItemRenderer
from sldb.api.views.static_site_pages import PageViews, load_cover, page_view_choices, resolve_pages
from sldb.api.views.static_site_report import StaticSiteReport
from sldb.api.views.static_site_write import write_site
from sldb.core.exceptions import SLDBValidationError

__all__ = ["ItemRenderer", "PageViews", "export_static_site"]


def _cover_arg(cover_view: str | None, cover_document: str | None) -> tuple[str, bool]:
    if cover_view and cover_document:
        raise SLDBValidationError("pass only one cover: cover_view or cover_document, not both")
    if cover_document:
        return cover_document, True
    if cover_view:
        return cover_view, False
    raise SLDBValidationError("export_static_site needs a cover: cover_view=NAME or cover_document=REF")


def export_static_site(
    store: str | Path | None,
    output: str | Path,
    *,
    cover_view: str | None = None,
    cover_document: str | None = None,
    page_views: PageViews = None,
    pythonpath: str | None = None,
    item_renderer: ItemRenderer | None = None,
) -> StaticSiteReport:
    """Export `store` to a static HTML site in `output`, covered by a view or a composition.

    Args:
        store: The store to read (path, alias, or None to discover it).
        output: Directory of the site; created when missing, pages of a previous export
            that this one no longer generates are removed from it.
        cover_view: The composed view whose documents become the site: `index.html` links
            one page per distinct document of its sections, in cover order. A name that is
            not a view is read as a composition document (see `cover_document`).
        cover_document: A composition document ref (`Model/name`, `Model:name`, bare name or
            tracked path) whose payload `categories` (each with its items) become the index
            sections and one page per item's document. Mutually exclusive with `cover_view`.
        page_views: Which view resolves each document's page: a `{model: view}` mapping, an
            iterable of view names tried in order, or None to discover every view besides
            the cover declaring exactly one required parameter. A page view must declare
            exactly one parameter; it is run with it set to the document's name.
        pythonpath: Where the store's models are imported from, as in the other readings.
        item_renderer: Optional callable receiving one document (its payload mapping, with
            `export_id`/`model`/`name`, also as attributes) and returning HTML/SVG to embed
            verbatim in that document's page. sldb does not render diagrams itself.

    Returns:
        A `StaticSiteReport` with the cover, one page per document and every file written.

    Raises:
        SLDBDocumentTargetError: The cover (view or composition document, or an item of the
            composition), or a named page view, is not in the store.
        SLDBValidationError: Both covers or neither are given, the cover document has no
            `categories`, a page view declares other than exactly one parameter, or two
            documents would be written to the same page file.
    """
    store_path = open_store(store, mode="readonly").store_path
    out = Path(output)
    cover_name, is_document = _cover_arg(cover_view, cover_document)
    catalog, cover = load_cover(store_path, cover_name, pythonpath, is_document=is_document)
    by_model, candidates = page_view_choices(page_views, catalog, cover_name)
    pages, view_results = resolve_pages(store_path, pythonpath, cover, by_model, candidates, catalog)
    files = build_files(store_path, pythonpath, catalog, cover_name, cover, pages, view_results, item_renderer)
    write_site(out, files)
    return StaticSiteReport(output=str(output), cover=cover_name, pages=pages, files=sorted(files))
