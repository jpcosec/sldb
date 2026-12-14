"""The primitive directories of a store: project, `core/`, cache and config.

`layout` re-exports these and builds every derived path (index and shard paths) on them.
"""

from __future__ import annotations

from pathlib import Path

CACHE_DIR_NAME = ".sldb_cache"


def project_root(store_path: Path) -> Path:
    return store_path.resolve().parent


def core_dir(store_path: Path) -> Path:
    return store_path / "core"


def cache_dir(store_path: Path) -> Path:
    """`.sldb_cache/` beside the store directory, whatever that one is named (`kb/.sldb_custom` -> `kb/.sldb_cache`)."""
    return store_path.parent / CACHE_DIR_NAME


def runtime_dir(store_path: Path) -> Path:  # the cache, under the name every derived-index writer uses
    return cache_dir(store_path)


def config_dir(store_path: Path) -> Path:
    return store_path / ".config"


