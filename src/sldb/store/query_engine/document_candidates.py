"""Every tracked document of a store (and its direct links), read from the documents and
models indexes alone: rows cached by `document_rows_disk`, each carrying its model's bases.

Split out of `document_selection`, which chooses among these candidates by selector.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.store.federated_documents import linked_stores as _linked_stores
from sldb.store.io import load_documents_index, load_models_index, load_store_index
from sldb.store.layout import project_root
from sldb.store.model_origin import owner_entry
from sldb.store.query_engine.document_rows_disk import load_rows, rows_key, save_rows


def candidates(store_path: Path, include_linked: bool, alias: str | None) -> list[dict[str, Any]]:
    """Every tracked document of the store, then of its direct links (all of them, or `alias`)."""
    stores = [(store_path, None)] + [(path, name) for path, name in linked_stores(store_path) if include_linked or name == alias]
    key = rows_key(stores)
    kept = load_rows(store_path, key)
    if kept is not None:
        return kept
    rows = [row for path, name in stores for row in store_rows(path, name)]
    save_rows(store_path, key, rows)
    return rows


def linked_stores(store_path: Path) -> list[tuple[Path, str]]:
    """`(store path, alias)` of each direct link that is a store, by alias."""
    return sorted(_linked_stores(store_path), key=lambda link: link[1])


def store_rows(store_path: Path, alias: str | None) -> list[dict[str, Any]]:
    """One store's documents by path; `export_id` carries `alias:` when the store is linked."""
    root, rows = project_root(store_path), []
    for entry in load_store_index(store_path).models:
        models_index = load_models_index(root / entry.models_index)
        bases = model_bases(store_path, entry, models_index)
        for doc in load_documents_index(root / models_index.documents_index).documents:
            export_id = f"{entry.name}:{doc.name}" if alias is None else f"{alias}:{entry.name}:{doc.name}"
            rows.append({"export_id": export_id, "model": entry.name, "name": doc.name, "path": doc.path, "bases": bases, "store": alias})
    return sorted(rows, key=lambda row: row["path"])


def model_bases(store_path: Path, entry: Any, models_index: Any) -> list[str]:
    """The model's bases, every one above it; an inherited entry keeps them in its owner's index."""
    if models_index.base_models or not entry.origin:
        return list(models_index.base_models)
    owned = owner_entry(store_path, entry)
    if owned is None:
        return []
    owner, owner_model = owned
    return list(load_models_index(project_root(owner) / owner_model.models_index).base_models)
