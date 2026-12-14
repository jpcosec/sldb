"""Reading a model's roster from disk for `documents_hash`: its recorded hash, its
composed entries and the hash of those entries. Nothing here knows about the cache."""
from __future__ import annotations

from pathlib import Path

from sldb.store.hashing import hash_document_entries
from sldb.store.models import DocumentEntry


def on_disk_hash(s_path: Path, model_name: str) -> str | None:
    """The roster hash the index records — its own child, not the model node (which also folds
    in the contract): the cache keys on the document list only."""
    from sldb.store.io import load_models_index, load_store_index
    from sldb.store.layout import project_root

    entry = next((m for m in load_store_index(s_path).models if m.name == model_name), None)
    return None if entry is None else load_models_index(project_root(s_path) / entry.models_index).roster_hash


def compose_entries(s_path: Path, model_name: str) -> dict[str, DocumentEntry]:
    from sldb.store.io.shard_compose import compose_documents_entries

    return {e.name: e for e in compose_documents_entries(s_path, model_name)}


def hash_entries(entries: dict[str, DocumentEntry]) -> str:
    return hash_document_entries((e.name, e.hash_c, e.hash_d) for e in entries.values())
