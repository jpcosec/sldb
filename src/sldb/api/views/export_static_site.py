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

from pathlib import Path

from sldb.api.stores.open_store import open_store
from sldb.api.views.static_site_files import build_files
from sldb.api.views.static_site_pages import PageViews, load_cover, page_view_choices, resolve_pages
from sldb.api.views.static_site_report import StaticSiteReport
from sldb.api.views.static_site_write import write_site

__all__ = ["PageViews", "export_static_site"]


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
    catalog, cover = load_cover(store_path, cover_view)
    by_model, candidates = page_view_choices(page_views, catalog, cover_view)
    pages, view_results = resolve_pages(store_path, pythonpath, cover, by_model, candidates, catalog)
    files = build_files(store_path, pythonpath, catalog, cover_view, cover, pages, view_results)
    write_site(out, files)
    return StaticSiteReport(output=str(output), cover=cover_view, pages=pages, files=sorted(files))
