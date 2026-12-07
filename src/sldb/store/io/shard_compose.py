"""The store-wide (semantic) or per-model (sections, edges, documents) aggregate, composed from
the per-document records of the SQLite index (PLAN 15 capa 5): one query per model."""

from __future__ import annotations

from pathlib import Path

from sldb.store.io.shards import load_named_shards, load_shards
from sldb.store.models import DocEdges, DocSections, DocumentEntry, SemanticDocumentRecord


def compose_semantic_documents(store_path) -> dict[str, SemanticDocumentRecord]:
    from sldb.store.io import index_db
    from sldb.store.layout import semantic_shards_dir

    store_path = Path(store_path)
    probe = index_db.key_of(semantic_shards_dir(store_path, "_") / "_.yaml")
    models = index_db.models_of_kind(probe) if probe.db_path.is_file() else []
    out: dict[str, SemanticDocumentRecord] = {}
    for model in models:
        out.update(load_named_shards(semantic_shards_dir(store_path, model), SemanticDocumentRecord))
    return out


def compose_sections_documents(store_path, model_name: str) -> list[DocSections]:
    from sldb.store.layout import sections_shards_dir

    return load_shards(sections_shards_dir(Path(store_path), model_name), DocSections)


def compose_edges_documents(store_path, model_name: str, copy: bool = True) -> list[DocEdges]:
    """Every edges record of one model's documents, by name (the model's own record and the
    store's are single records: `layout.edges_model_shard_path` / `edges_store_shard_path`).
    `copy=False`: the cached instances themselves, for a caller that only reads them."""
    from sldb.store.layout import edges_shards_dir

    return load_shards(edges_shards_dir(Path(store_path), model_name), DocEdges, copy)


def compose_documents_entries(store_path, model_name: str) -> list[DocumentEntry]:
    """Every document row of one model, by name — the same shape a per-model
    DocumentsIndex.documents list always had (PLAN 15 capa 7)."""
    from sldb.store.layout import documents_shards_dir

    return load_shards(documents_shards_dir(Path(store_path), model_name), DocumentEntry)
