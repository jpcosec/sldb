"""The generation of a store's index, preparing the index first when it has none."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.stores.open_store import open_store
from sldb.api.stores.store_argument import store_path_of
from sldb.store.io import index_db


def index_generation(store: str | Path | Any) -> int:
    """The index generation of `store`, after preparing its index when it was not built.

    The generation moves on every committed write to the index, so it names the index's
    current contents for a caller caching what it derived from them.
    """
    store_path = store_path_of(store)
    if not index_db.is_built(store_path):
        open_store(store_path, mode="readonly")
    return index_db.generation(store_path)
