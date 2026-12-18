"""Create an AnnotationDoc on a document of the store, and list the annotations of a target.

The target is resolved with `resolve_target` (the lookup `referrers` uses): a name no document
has is `SLDBDocumentTargetError` and nothing is written. The annotations of a target are its
`referrers` through the `target` field of AnnotationDoc, so the list is the graph's own edges.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from sldb.edges.reference_target import resolve_target
from sldb.edges.referrers import referrers
from sldb.core.exceptions import SLDBDocumentTargetError, SLDBStoreError
from sldb.stores.documents.create_document import create_document
from sldb.stores.documents.document_serialization import doc_version
from sldb.stores.documents.document_reference import DocumentReference
from sldb.stores.open_store import open_store
from sldb.stores.schema.model_registry.add_model import add_model
from sldb.stores.schema.model_registry.load_registered_model import load_registered_model
from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.store.query import load_runtime_documents

MODEL = "AnnotationDoc"
MODEL_REF = "sldb.models.annotation_doc:AnnotationDoc"


def create_annotation(store: str | Path | None, target: str, fields: dict[str, Any], pythonpath: str | None = None) -> DocumentReference:
    """Create an AnnotationDoc on `target` (any `name`, `Model/name` or `Model:name`) and track it.

    `fields` holds `body`, `creator` and optionally `title`, `selector_field`, `selector_exact`,
    `motivation`, `status`, `created` and `name`.

    Raises:
        SLDBDocumentTargetError: `target` is no tracked document; nothing is written.
        SLDBValidationError: the payload is not a valid AnnotationDoc.
    """
    export_id = _export_id(store, target)
    payload = _payload(export_id, fields)
    _register(store, pythonpath)
    name = str(fields.get("name") or f"annotation-{uuid4().hex[:10]}")
    return create_document(store, MODEL, _path(store, name), payload, name=name, pythonpath=pythonpath)


def list_annotations(store: str | Path | None, target: str, pythonpath: str | None = None) -> list[dict[str, Any]]:
    """The annotations of `target`, oldest first, as `{id, name, **payload}`.

    Raises:
        SLDBDocumentTargetError: `target` is no tracked document.
    """
    export_id = _export_id(store, target)
    sources = {r.source for r in referrers(store, export_id, pythonpath) if r.field == "target" and r.source.startswith(f"{MODEL}:")}
    docs = [d for d in _documents(store, pythonpath) if f"{MODEL}:{d.name}" in sources]
    return sorted(({"id": f"{MODEL}:{d.name}", "name": d.name, **d.payload} for d in docs), key=lambda a: a.get("created", ""))


def annotation_version(store: str | Path | None, name: str, pythonpath: str | None = None) -> str | None:
    """The version token (`content_hash`) of the annotation `name`, the one a client echoes back on save."""
    return next((doc_version(d) for d in _documents(store, pythonpath) if d.name == name and d.model_name == MODEL), None)


def _documents(store: str | Path | None, pythonpath: str | None) -> list[Any]:
    return load_runtime_documents(open_store(store, mode="readonly").store_path, resolve_model_ref, pythonpath)


def _export_id(store: str | Path | None, target: str) -> str:
    resolved = resolve_target(open_store(store, mode="readonly"), None, target)
    if resolved.export_id is None:
        raise SLDBDocumentTargetError(f"Unknown document target: {target}")
    return resolved.export_id


def _payload(export_id: str, fields: dict[str, Any]) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    keys = ("title", "selector_field", "selector_exact", "body", "creator", "motivation", "status", "created")
    payload = {"title": f"Annotation on {export_id}", "created": now, **{k: fields[k] for k in keys if k in fields}}
    return {"selector_field": "", "selector_exact": "", "motivation": "commenting", "status": "open", **payload, "target": export_id}


def _register(store: str | Path | None, pythonpath: str | None) -> None:
    try:
        load_registered_model(open_store(store, mode="readonly").store_path, MODEL, pythonpath)
    except SLDBStoreError:
        add_model(store, MODEL_REF, pythonpath)


def _path(store: str | Path | None, name: str) -> Path:
    return open_store(store, mode="readonly").project_root / "annotations" / f"{name}.md"
