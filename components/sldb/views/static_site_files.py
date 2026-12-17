"""The files of a static site export: cover, search, one page per document, manifest."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sldb.stores.documents.document_render import extract_document_payload, render_document_markdown
from sldb.views.static_site_cover import cover_html
from sldb.views.static_site_document import document_html
from sldb.views.static_site_html import search_html
from sldb.views.static_site_links import incoming_links, outgoing_links
from sldb.views.static_site_markdown import markdown_to_html
from sldb.views.static_site_item_document import ItemDocument, ItemRenderer
from sldb.views.static_site_page import StaticSitePage
from sldb.views.static_site_pages import runtime_ref
from sldb.views.static_site_rows import cover_sections
from sldb.store.edge_index.node_ids import doc_node_id


def _indexes(pages: list[StaticSitePage]) -> tuple[dict[str, str], dict[str, str], dict[str, str]]:
    urls = {p.export_id: p.url for p in pages}
    titles = {p.export_id: p.title for p in pages}
    by_ref = {**urls, **{f"{p.model}/{p.name}": p.url for p in pages}}
    return urls, titles, by_ref


def _manifest(files: dict[str, str]) -> str:
    return json.dumps({"files": sorted([*files, "manifest.json"])}, sort_keys=True) + "\n"


def _rendered_markdown(store_path: Path, pythonpath: str | None, ref: str) -> str:
    try:
        return render_document_markdown(store_path, pythonpath, ref)
    except Exception:  # a document whose template does not render keeps its sheet as the page
        return ""


def _render_item(renderer: ItemRenderer | None, page: StaticSitePage, payload: dict[str, Any]) -> str:
    if renderer is None:
        return ""
    return renderer(ItemDocument(payload, page.export_id, page.model, page.name)) or ""


def _document_file(store_path: Path, pythonpath: str | None, page: StaticSitePage, view_result: dict[str, Any] | None, urls: dict[str, str], titles: dict[str, str], by_ref: dict[str, str], item_renderer: ItemRenderer | None = None) -> str:
    ref = runtime_ref(page)
    payload = extract_document_payload(store_path, pythonpath, ref)
    incoming, fields = incoming_links(store_path, pythonpath, page, urls, titles)
    body = _rendered_markdown(store_path, pythonpath, ref)
    rendered = _render_item(item_renderer, page, payload)
    return document_html(page, payload=payload, body_html=markdown_to_html(body), rendered_html=rendered, view_result=view_result, outgoing=outgoing_links(payload, by_ref, page.export_id), incoming=incoming, incoming_field=lambda label, _f=fields: _f.get(label, ""))


def _search_entry(page: StaticSitePage, payload: dict[str, Any]) -> dict[str, Any]:
    text = " ".join([page.title, page.name, page.model, page.export_id] + [str(v) for v in payload.values() if isinstance(v, (str, int, float, bool))])
    return {"export_id": page.export_id, "address": doc_node_id(page.export_id), "model": page.model, "name": page.name, "title": page.title, "url": page.url, "text": text}


def search_index(pages: list[StaticSitePage], store_path: Path, pythonpath: str | None) -> str:
    entries = [_search_entry(p, extract_document_payload(store_path, pythonpath, runtime_ref(p))) for p in pages]
    return json.dumps(entries, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


def _initial_files(catalog: dict[str, dict[str, Any]], cover_view: str, cover: dict[str, Any], pages: list[StaticSitePage], urls: dict[str, str], titles: dict[str, str], store_path: Path, pythonpath: str | None) -> dict[str, str]:
    title = (catalog.get(cover_view) or {}).get("title") or cover.get("title") or cover_view
    cover_page = cover_html(title, cover_sections(cover), urls.__getitem__, lambda eid: titles.get(eid, eid), cover)
    return {"index.html": cover_page, "search.html": search_html(), "search-index.json": search_index(pages, store_path, pythonpath)}


def build_files(store_path: Path, pythonpath: str | None, catalog: dict[str, dict[str, Any]], cover_view: str, cover: dict[str, Any], pages: list[StaticSitePage], view_results: list[dict[str, Any] | None], item_renderer: ItemRenderer | None = None) -> dict[str, str]:
    urls, titles, by_ref = _indexes(pages)
    files = _initial_files(catalog, cover_view, cover, pages, urls, titles, store_path, pythonpath)
    for page, result in zip(pages, view_results):
        files[page.url] = _document_file(store_path, pythonpath, page, result, urls, titles, by_ref, item_renderer)
    files["manifest.json"] = _manifest(files)
    return files
