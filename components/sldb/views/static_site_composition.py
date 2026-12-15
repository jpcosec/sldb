"""A composition document as the cover of a static site export.

The composition is the format the surface mounts: a payload with `categories`, each a name
and its items (`diagrams`, or `items`/`documents`/`entries`). An item names its document by
`ref`/`document`/`export_id`, by `model` with `name`/`id`, or by a bare `id`/`name`/`key`
(a `Model:name`, `Model/name`, bare name or tracked path). The result is shaped like a view
result (`sections` of rows) so the rest of the export treats both covers alike: categories
are the index sections and every distinct item's document gets one page.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from sldb.stores.documents.document_render import extract_document_payload
from sldb.stores.documents.select_documents import select_documents
from sldb.core.exceptions import SLDBDocumentTargetError, SLDBValidationError

ITEM_KEYS = ("diagrams", "items", "documents", "entries", "docs")


def _row_ref(row: Mapping[str, Any]) -> str:
    if str(row["export_id"]).startswith(f"{row['model']}:"):
        return f"{row['model']}/{row['name']}"
    return f"{str(row['export_id']).split(':', 1)[0]}:{row['model']}/{row['name']}"


def _item_refs(item: Any) -> list[str]:
    if isinstance(item, str):
        return [item]
    if not isinstance(item, Mapping):
        return []
    refs = [str(item[k]) for k in ("ref", "document", "export_id", "doc") if item.get(k)]
    if item.get("model") and (item.get("name") or item.get("id")):
        refs.append(f"{item['model']}/{item.get('name') or item['id']}")
    refs += [str(item[k]) for k in ("id", "name", "key") if item.get(k)]
    return list(dict.fromkeys(refs))


def _resolve_item(store_path: Path, item: Any) -> dict[str, Any]:
    refs = _item_refs(item)
    for ref in refs:
        try:
            return dict(select_documents(store_path, {"ref": ref}, expect="one")[0])
        except SLDBDocumentTargetError:
            continue
    raise SLDBDocumentTargetError(f"Unknown document in composition item {item!r} (tried {refs})")


def _category_name(category: Mapping[str, Any], index: int) -> str:
    for key in ("name", "title", "category", "key"):
        if category.get(key):
            return str(category[key])
    return f"category-{index + 1}"


def _category_rows(store_path: Path, category: Any) -> list[dict[str, Any]]:
    if not isinstance(category, Mapping):
        raise SLDBValidationError(f"composition category is not an object: {category!r}")
    items = next((category[k] for k in ITEM_KEYS if isinstance(category.get(k), list)), None)
    if items is None:
        raise SLDBValidationError(f"composition category {category!r} has no item list ({ITEM_KEYS})")
    return [_resolve_item(store_path, item) for item in items]


def _sections(store_path: Path, categories: list[Any]) -> dict[str, Any]:
    sections: dict[str, Any] = {}
    for index, category in enumerate(categories):
        rows = _category_rows(store_path, category)
        sections.setdefault(_category_name(category, index), {"rows": []})["rows"].extend(rows)
    return sections


def composition_cover(store_path: Path, pythonpath: str | None, ref: str) -> dict[str, Any]:
    """The composition document `ref` as a cover: categories as sections of document rows."""
    row = dict(select_documents(store_path, {"ref": ref}, expect="one")[0])
    payload = extract_document_payload(store_path, pythonpath, _row_ref(row))
    categories = payload.get("categories")
    if not isinstance(categories, list):
        raise SLDBValidationError(f"cover document {ref!r} is not a composition: payload has no 'categories' list")
    title = payload.get("title") if isinstance(payload.get("title"), str) and payload["title"].strip() else row["name"]
    return {"view": row["export_id"], "params": {}, "title": title, "document": row["export_id"], "sections": _sections(store_path, categories)}
