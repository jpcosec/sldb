"""The documents a store tracks, read from its indexes alone.

No model class is imported and no payload extracted, so the documents of a linked store can be
listed or checked even when its models do not import from the caller's Python path.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.store.io import index_documents, load_store_index


def indexed_documents(store_path: Path) -> list[dict[str, str]]:
    """`{name, model, path}` of every tracked document, by model and name: one query to the
    SQLite index, not one composed roster per model.

    Args:
        store_path: The store's `.sldb` directory.
    """
    registered = {entry.name for entry in load_store_index(store_path).models}
    return [{"name": name, "model": model, "path": path} for model, name, path in index_documents.tracked_rows(store_path) if model in registered]


def indexed_entries(store_path: Path) -> list[dict[str, Any]]:
    """`{name, model, path, source_hash, mtime_ns, size}` of every tracked document in one SQLite query."""
    registered = {entry.name for entry in load_store_index(store_path).models}
    rows = index_documents.document_entry_rows(store_path)
    return [
        {"name": name, "model": model, "path": path, "source_hash": sh, "mtime_ns": mt, "size": sz}
        for model, name, path, sh, mt, sz in rows
        if model in registered
    ]


def indexed_payload(store_path: Path, model: str, name: str) -> dict[str, Any] | None:
    """The indexed row and projected payload for `(model, name)`, or None if absent."""
    row = index_documents.document_payload(store_path, model, name)
    if row is None:
        return None
    path, source_hash, mtime_ns, size, payload = row
    return {"model": model, "name": name, "path": path, "source_hash": source_hash, "mtime_ns": mtime_ns, "size": size, "payload": payload}
