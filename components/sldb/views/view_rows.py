"""The rows of a section: `select_documents` with `{param}` filled, each row with its projected fields."""

from __future__ import annotations

import re
from copy import deepcopy
from pathlib import Path
from typing import Any, Callable

from sldb.stores.documents.select_documents import select_documents
from sldb.views.view_computed import computed_fields, ordered_fields
from sldb.store.io.index_documents import document_rows
from sldb.core.exceptions import SLDBValidationError

PLACEHOLDER = re.compile(r"\{([A-Za-z_]\w*)\}")
ROW_KEYS = ("export_id", "model", "name", "path")


def section_rows(store_path: Path, index: Any, section: Any, values: dict[str, str], payloads_for: Callable[[list[dict[str, str]]], dict[str, dict[str, Any]]] | None = None) -> list[dict[str, Any]]:
    """`{export_id, model, name, path, version, fields}` per selected document, in selection order.

    `version` is the document's `content_hash`, the token `apply_batch` contrasts
    `expected_version` against: a client edits a row with it, while the view's `revision`
    (which also moves when the ViewDoc changes) only keys the whole result. A row from a
    linked store has `version` None: edit it through its own store.

    `payloads_for` loads the complete payloads of just the rows naming a field the index
    projection lacks (a nested model, a list of them, or a field outside `__indexed__`):
    only those rows' documents are read. `*` keeps meaning every projected field."""
    chosen = select_documents(store_path, substituted(section.select, values))
    projected_payloads = [projected(index, found["export_id"]) for found in chosen]
    complete: dict[str, dict[str, Any]] = {}
    if payloads_for is not None and "*" not in section.fields:
        needing = [found for found, payload in zip(chosen, projected_payloads)
                   if any(name not in payload for name in section.fields)]
        if needing:
            complete = payloads_for(needing)
    versions = document_versions(store_path)
    rows = [row_of(found, section.fields, payload, complete.get(found["export_id"]), versions.get(found["export_id"]))
            for found, payload in zip(chosen, projected_payloads)]
    for row, payload in zip(rows, projected_payloads):
        if section.computed:
            row["fields"].update(computed_fields({**payload, **complete.get(row["export_id"], {})}, section.computed))
        if section.order:
            row["fields"] = ordered_fields(row["fields"], section.order)
    return rows


def document_versions(store_path: Path) -> dict[str, str]:
    """`{export_id: content_hash}` of every tracked document of the store: the `version`
    of a row or, with `fields`, of a neighbour (a linked export id is absent, so its
    version reads as None, as a linked row's does)."""
    return {f"{model}:{name}": content for model, name, _path, _source, content, _mtime, _size in document_rows(store_path)}


def substituted(select: dict[str, Any], values: dict[str, str]) -> dict[str, Any]:
    """The selector with every `{param}` filled: in `where` as a string literal of the
    predicate (where_subject's syntax; a value holding a quote cannot be written), elsewhere
    as the text itself."""
    filled = {}
    for key, value in select.items():
        filled[key] = PLACEHOLDER.sub(lambda m: _filled(values, m.group(1), key == "where"), value) if isinstance(value, str) else value
    return filled


def _filled(values: dict[str, str], name: str, quoted: bool) -> str:
    if name not in values:
        raise SLDBValidationError(f"param {name!r} has no value: give it or declare a default")
    if quoted and '"' in values[name]:
        raise SLDBValidationError(f"param {name!r} cannot hold a double quote: {values[name]!r}")
    return f'"{values[name]}"' if quoted else values[name]


def resolve_params(view: Any, given: dict[str, Any]) -> dict[str, str]:
    """The values the view runs with (q15): every given param declared and a string, every
    required one present, defaults filled; in declaration order."""
    declared = {param.name: param for param in view.params}
    check_params(view.name, declared, given)
    values = {name: given.get(name, param.default) for name, param in declared.items()}
    return {name: value for name, value in values.items() if value is not None}


def check_params(view: str, declared: dict[str, Any], given: dict[str, Any]) -> None:
    unknown = sorted(set(given) - set(declared))
    if unknown:
        raise SLDBValidationError(f"view {view!r} declares no params {unknown}")
    missing = sorted(name for name, param in declared.items() if param.required and name not in given)
    if missing:
        raise SLDBValidationError(f"view {view!r} requires params {missing}")
    not_text = sorted(name for name, value in given.items() if not isinstance(value, str))
    if not_text:
        raise SLDBValidationError(f"params must be strings: {not_text}")


def row_of(found: dict[str, str], fields: list[str], payload: dict[str, Any], complete: dict[str, Any] | None = None, version: str | None = None) -> dict[str, Any]:
    """The row of one selected document, its `fields` read from the index's projection (`payload`);
    a named field the projection lacks (nested values are never projected) is read from the
    document itself through `complete`, its complete payload, when one is given."""
    if "*" in fields:
        chosen = dict(payload)
    else:
        chosen = {name: payload.get(name) for name in fields}
        if complete is not None:
            for name in fields:
                if name not in payload:
                    chosen[name] = deepcopy(complete.get(name))
    return {**{key: found[key] for key in ROW_KEYS}, "version": version, "fields": chosen}


def projected(index: Any, export_id: str) -> dict[str, Any]:
    """A document's projected payload as the index holds it; empty when the index lacks it."""
    node = index.node(export_id)
    return dict(node.payload) if node is not None else {}
