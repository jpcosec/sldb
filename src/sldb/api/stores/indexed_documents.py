"""The documents a store tracks, read from its indexes alone.

No model class is imported and no payload extracted, so the documents of a linked store can be
listed or checked even when its models do not import from the caller's Python path.
"""

from __future__ import annotations

from pathlib import Path

from sldb.store.io import index_documents, load_store_index


def indexed_documents(store_path: Path) -> list[dict[str, str]]:
    """`{name, model, path}` of every tracked document, by model and name: one query to the
    SQLite index, not one composed roster per model.

    Args:
        store_path: The store's `.sldb` directory.
    """
    registered = {entry.name for entry in load_store_index(store_path).models}
    return [{"name": name, "model": model, "path": path} for model, name, path in index_documents.tracked_rows(store_path) if model in registered]
