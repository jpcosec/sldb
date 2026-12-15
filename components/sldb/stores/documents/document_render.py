"""Render and extract one document through its model, the wiki's path.

``sldb render`` runs ``render_model_markdown`` over a payload and ``sldb extract``
runs ``extract_model_data`` over markdown; this module reuses those exact runtime
functions against a tracked document's payload and model type, so the HTTP
surface renders with the same template engine the CLI (and AntonIA's wiki) uses.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.documents.document_payload import runtime_document
from sldb.stores.schema.model_registry.load_registered_model import load_registered_model
from sldb.store.layout import project_root


def render_document_markdown(store_path: Path, pythonpath: str | None, doc_ref: str) -> str:
    """The document rendered from its template, via the CLI's renderer.

    Composition refs resolve against the project root, never the process CWD: a tracked
    document composes the same from any directory, which is what a server needs.
    """
    from sldb.runtime.validation import render_model_markdown

    doc = runtime_document(store_path, pythonpath, doc_ref)
    return render_model_markdown(doc.model_type, doc.payload, project_root(store_path))


def render_model_template(store_path: Path, pythonpath: str | None, model_name: str) -> str:
    """The model's rendering recipe: its ``__template__``, as sample text."""
    return load_registered_model(store_path, model_name, pythonpath).model_type.__template__


def _resolve_model_type(model: type | str, store_path: Path | None, pythonpath: str | None) -> type:
    if not isinstance(model, str):
        return model
    if store_path is None:
        raise ValueError("A registered model name needs `store_path` to look it up.")
    return load_registered_model(store_path, model, pythonpath).model_type


def _payload_differences(expected: dict[str, Any], actual: dict[str, Any]) -> dict[str, Any]:
    differences = {}
    for field in sorted(set(expected) | set(actual)):
        if expected.get(field) != actual.get(field):
            differences[field] = {"expected": expected.get(field), "actual": actual.get(field)}
    return differences


def render_model_with_roundtrip(model: type | str, payload: dict[str, Any], *, store_path: Path | None = None, pythonpath: str | None = None, ref_root: Path | None = None) -> dict[str, Any]:
    """Render `payload` under `model` to Markdown and validate the round trip, writing nothing.

    `model` is a model class or the name of a model registered in `store_path` (looked up with
    `pythonpath`); composition refs resolve against `ref_root`, or the store's project root when
    a store is given. Returns `markdown`, `ok`, `differences` and `extracted_payload`: `ok` needs
    the runtime validation to pass and the payload to extract back unchanged, and `differences`
    maps each changed field to its `expected` (normalized payload) and `actual` (extracted)
    values (None when a side lacks the field). Nothing is written, so a caller can check a
    payload before deciding to save it.
    """
    model_type = _resolve_model_type(model, store_path, pythonpath)
    root = ref_root if ref_root is not None else (project_root(store_path) if store_path is not None else None)
    return _roundtrip_report(model_type, payload, root)


def _roundtrip_report(model_type: type, payload: dict[str, Any], root: Path | None) -> dict[str, Any]:
    """The render of `payload`, whether it reads back valid and identical, and what differs."""
    from sldb.runtime.validation import render_model_markdown, validate_model_input_roundtrip

    rendered = render_model_markdown(model_type, payload, root)
    valid, details = validate_model_input_roundtrip(model_type, rendered)
    expected = model_type(**payload).model_dump(mode="json", exclude_none=True)
    differences = _payload_differences(expected, details["extracted_payload"])
    return {"markdown": rendered, "ok": valid and not differences, "differences": differences, "extracted_payload": details["extracted_payload"]}


def extract_document_payload(store_path: Path, pythonpath: str | None, doc_ref: str) -> dict[str, Any]:
    """The extracted payload only, no markdown — the runtime payload as extracted."""
    doc = runtime_document(store_path, pythonpath, doc_ref)
    return dict(doc.payload)