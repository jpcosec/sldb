"""GET /graph: every tracked document, plus the models whose documents are missing.

A model that cannot be imported takes every document it tracks out of the
listing, because ``sldb.store.query._load_one`` resolves each model and skips it
when resolution fails. That silence is what makes a partially broken store look
like a small one, so the models responsible are declared alongside the documents.

A document its model rejects does not abort the listing either: the load is
``load_runtime_documents(on_invalid="skip")``, so the sound documents are served
and each rejected one is named under ``invalid`` with its path, model and error.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api import load_runtime_documents, serialize_document
from sldb.cli.serve.unavailable_models import unavailable_models


def _load_tolerant(store_path: Path, pythonpath: str):
    """The store's documents with the invalid ones named instead of aborting the load."""
    return load_runtime_documents(store_path, pythonpath, on_invalid="skip")


def graph_documents(store_path: Path, pythonpath: str) -> list[dict[str, Any]]:
    """Every sound tracked document of the store, serialized for the graph surface.

    Args:
        store_path: Path of the ``.sldb`` store being served.
        pythonpath: Import root for resolving the document models.

    Returns:
        One serialized record per document that could be loaded.
    """
    return [serialize_document(doc) for doc in _load_tolerant(store_path, pythonpath).documents]


def graph_payload(store_path: Path, pythonpath: str) -> dict[str, Any]:
    """The sound documents of the store, the rejected ones and any unavailable models.

    Args:
        store_path: Path of the ``.sldb`` store being served.
        pythonpath: Import root for resolving the document models.

    Returns:
        ``{documents, invalid, unavailable}``; both lists are empty for a healthy store,
        and ``invalid`` entries carry ``{path, model, error, store}``.
    """
    loaded = _load_tolerant(store_path, pythonpath)
    unavailable = unavailable_models(store_path, pythonpath)
    return {
        "documents": [serialize_document(doc) for doc in loaded.documents],
        "invalid": [
            {"path": doc.path, "model": doc.model, "error": doc.error, "store": doc.store}
            for doc in loaded.invalid
        ],
        "unavailable": [model.model_dump(mode="json") for model in unavailable],
    }
