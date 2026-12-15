"""The `CodeAnchorDoc`s of a store, one at a time: only that model's roster is read and each
document is extracted on demand and dropped by the caller, never through the runtime cache
that holds every document of every model for the life of the process."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterator

from sldb.anchors.anchor_docs import MODEL, AnchorDocument, ref_root
from sldb.store.codec import default_codec
from sldb.store.io import load_documents_index, load_models_index, load_store_index
from sldb.store.layout import project_root
from sldb.store.model_resolution import resolve_model_type
from sldb.store.source_read import guarded_text


def anchor_roster(store: str | Path | None, pythonpath: str | None) -> tuple[Path, Any, list]:
    """`(store_path, CodeAnchorDoc class or None, its document entries)`: the roster only,
    no document extracted; [] when the model is not registered or does not resolve."""
    from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
    from sldb.stores.open_store import open_store

    location = open_store(store, mode="readonly")
    root = project_root(location.store_path)
    entry = next((m for m in load_store_index(location.store_path).models if m.name == MODEL), None)
    cls = resolve_model_type(resolve_model_ref, entry.model_ref, pythonpath, root) if entry else None
    entries = load_documents_index(root / load_models_index(root / entry.models_index).documents_index).documents if cls else []
    return location.store_path, cls, list(entries)


def anchor_at(store_path: Path, model_type: Any, name: str, path: str) -> AnchorDocument | None:
    """One anchor document extracted from its file, or None when the file is not read."""
    root = project_root(store_path)
    text = guarded_text(root, root / path) if model_type is not None else None
    if text is None:
        return None
    payload = dict(default_codec.extract(model_type, text))
    return AnchorDocument(ref_root(store_path, str(payload.get("ref", ""))), name, path, payload)


def iter_anchor_documents(store: str | Path | None, pythonpath: str | None) -> Iterator[AnchorDocument]:
    """Every tracked `CodeAnchorDoc`, extracted one by one in roster order; the caller drops
    each payload before asking for the next, so the peak is one document, not the store."""
    store_path, cls, entries = anchor_roster(store, pythonpath)
    for entry in entries:
        if (doc := anchor_at(store_path, cls, entry.name, entry.path)) is not None:
            yield doc
