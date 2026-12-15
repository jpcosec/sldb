"""`.sldb/` (`store.yaml` and `semantic_dag.yaml`, versioned; `core/index.sqlite`, the derived
index, ignored) and its sibling `.sldb_cache/` (other caches, ignored). Paths under `core/` and
the cache name index rows (`index_db.key_of`)."""

from __future__ import annotations

from pathlib import Path

from sldb.store.shard_paths import (
    semantic_shards_dir,
    semantic_shard_path,
    sections_shards_dir,
    sections_shard_path,
    edges_store_shard_path,
    edges_shards_root,
    edges_model_shard_path,
    edges_shards_dir,
    edges_shard_path,
    model_name_of_sections_path,
    documents_shards_dir,
    documents_shard_path,
    model_name_of_documents_path,
)
from sldb.store.store_paths import CACHE_DIR_NAME, cache_dir, config_dir, core_dir, project_root, runtime_dir

__all__ = [
    "semantic_shards_dir",
    "semantic_shard_path",
    "sections_shards_dir",
    "sections_shard_path",
    "edges_store_shard_path",
    "edges_shards_root",
    "edges_model_shard_path",
    "edges_shards_dir",
    "edges_shard_path",
    "model_name_of_sections_path",
    "documents_shards_dir",
    "documents_shard_path",
    "model_name_of_documents_path",
    "CACHE_DIR_NAME",
    "cache_dir",
    "config_dir",]


def store_index_path(store_path: Path) -> Path:
    return core_dir(store_path) / "store_index.yaml"


def legacy_store_index_path(store_path: Path) -> Path:
    return store_path / "store_index.yaml"


def semantic_index_path(store_path: Path) -> Path:
    return runtime_dir(store_path) / "semantic_index.yaml"


def legacy_semantic_index_path(store_path: Path) -> Path:
    return store_path / "semantic_index.yaml"


def semantic_dag_path(store_path: Path) -> Path:
    return runtime_dir(store_path) / "semantic_dag.yaml"


def declared_semantic_dag_path(store_path: Path) -> Path:
    """The hand-written tag declarations (parents no name implies, equivalences), versioned
    beside `store.yaml` — the one part of the semantic DAG a rebuild cannot re-derive."""
    return store_path / "semantic_dag.yaml"


def legacy_semantic_dag_path(store_path: Path) -> Path:
    return declared_semantic_dag_path(store_path)


def lock_path(store_path: Path) -> Path:
    return runtime_dir(store_path) / "locks" / "store.lock"


def _index_relpath(store_path: Path, *parts: str) -> str:
    """A store index's path relative to the project root, from the store's real directory name:
    a store named `.sldb_custom` records `.sldb_custom/core/...`, not a phantom `.sldb/core/...`."""
    root = project_root(store_path).resolve()
    return str((store_path.resolve() / Path(*parts)).relative_to(root))


def models_index_relpath(store_path: Path, model_name: str) -> str:
    return _index_relpath(store_path, "core", "models", f"{model_name}.yaml")


def documents_index_relpath(store_path: Path, model_name: str) -> str:
    return _index_relpath(store_path, "core", "documents", f"{model_name}.yaml")


def sections_index_relpath(store_path: Path, model_name: str) -> str:
    """A key, not a file: the shards live in `.sldb_cache/`, but the models index still records
    this legacy-shaped path and `SectionsIndexIO` reads the store and model name out of it."""
    return _index_relpath(store_path, "runtime", "sections", f"{model_name}.yaml")


def store_exists(store_path: Path) -> bool:
    """Its index holds its root, or it has what the index is built from (store.yaml, an old YAML index)."""
    from sldb.store.io import index_db

    sources = (store_path / "store.yaml", store_index_path(store_path), legacy_store_index_path(store_path))
    return index_db.has_store(store_path) or any(path.is_file() for path in sources)

