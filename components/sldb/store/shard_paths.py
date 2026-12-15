"""The per-model and per-document shard paths under `core/` and the runtime cache.

Relative index paths (`*_relpath` in `layout`) record these legacy-shaped keys, while
the shards themselves live under `core/documents/` and the cache dirs defined here.
"""

from __future__ import annotations

from pathlib import Path

from sldb.store.store_paths import core_dir, runtime_dir


def semantic_shards_dir(store_path: Path, model_name: str) -> Path:
    """One document's semantic contribution per file (PLAN 15 capa 5): a write touches only its own shard."""
    return runtime_dir(store_path) / "semantic" / model_name


def semantic_shard_path(store_path: Path, model_name: str, doc_name: str) -> Path:
    return semantic_shards_dir(store_path, model_name) / f"{doc_name}.yaml"


def sections_shards_dir(store_path: Path, model_name: str) -> Path:
    """One document's sections per file (PLAN 15 capa 5), keyed by the model name `sections_index_relpath` names."""
    return runtime_dir(store_path) / "sections" / model_name


def sections_shard_path(store_path: Path, model_name: str, doc_name: str) -> Path:
    return sections_shards_dir(store_path, model_name) / f"{doc_name}.yaml"


def edges_store_shard_path(store_path: Path) -> Path:
    """The store's own contribution to the edge index (store node, semantic DAG edges)."""
    return runtime_dir(store_path) / "edges.yaml"


def edges_shards_root(store_path: Path) -> Path:
    return runtime_dir(store_path) / "edges"


def edges_model_shard_path(store_path: Path, model_name: str) -> Path:
    """One model's contribution (model node, fields, extends), next to its documents' dir."""
    return edges_shards_root(store_path) / f"{model_name}.yaml"


def edges_shards_dir(store_path: Path, model_name: str) -> Path:
    """One document's edges per file, the same per-document pattern as sections."""
    return edges_shards_root(store_path) / model_name


def edges_shard_path(store_path: Path, model_name: str, doc_name: str) -> Path:
    return edges_shards_dir(store_path, model_name) / f"{doc_name}.yaml"


def model_name_of_sections_path(path: Path) -> str:
    """The model name a (legacy-shaped, still used as a key) per-model sections path names."""
    return path.stem


def documents_shards_dir(store_path: Path, model_name: str) -> Path:
    """One document's index entry per file (PLAN 15 capa 7): the Merkle tree's own leaf level."""
    return core_dir(store_path) / "documents" / model_name


def documents_shard_path(store_path: Path, model_name: str, doc_name: str) -> Path:
    return documents_shards_dir(store_path, model_name) / f"{doc_name}.yaml"


def model_name_of_documents_path(path: Path) -> str:
    """The model name a (legacy-shaped, still used as a key) per-model documents path names."""
    return path.stem


