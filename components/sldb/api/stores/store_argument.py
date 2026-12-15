"""Turn a store argument (path, alias or an opened location) into its `.sldb` directory."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.stores.store_discovery import _resolve_store_arg


def store_path_of(store: str | Path | Any) -> Path:
    """The `.sldb` directory `store` names: its own path when it is a location, resolved otherwise."""
    if hasattr(store, "store_path"):
        return Path(store.store_path)
    return _resolve_store_arg(str(store))
