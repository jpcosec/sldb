"""The project root of the store an argument names."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.stores.store_argument import store_path_of
from sldb.store.layout import project_root


def store_project_root(store: str | Path | Any) -> Path:
    """The directory holding the store `store` names (a path, alias or opened location)."""
    if hasattr(store, "project_root"):
        return Path(store.project_root)
    return project_root(store_path_of(store))
