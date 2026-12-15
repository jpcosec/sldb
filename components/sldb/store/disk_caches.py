"""Legacy loose caches in `.sldb_cache`, and how to forget them. `composed/*.json`, the
`document_rows/*.json` candidate rows and the loose `documents_dirty.json` are no longer
written (the composed index and the candidate rows are recomposed in memory from the SQLite
shards, the dirty sets live in the index); the names stay here only so a build still sweeps
files an older sldb left behind. Only `locks/` is meant to remain in `.sldb_cache`."""

from __future__ import annotations

import shutil
from pathlib import Path

from sldb.store.layout import cache_dir

LEGACY_DIRS = ("composed", "document_rows")
LEGACY_FILES = ("documents_dirty.json",)


def drop_disk_caches(store_path: Path) -> None:
    """Forget what earlier processes kept on disk of the composed edge index (legacy), of its
    document rows and of the dirty sets: the next read builds them again from the shards."""
    cache = cache_dir(store_path)
    for name in LEGACY_DIRS:
        shutil.rmtree(cache / name, ignore_errors=True)
    for name in LEGACY_FILES:
        (cache / name).unlink(missing_ok=True)
