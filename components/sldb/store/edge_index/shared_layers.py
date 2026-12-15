"""One `StoreLayer` per (store, link name, excluded tags), shared by every composition.

The calling store read alone and read with its links is read once per write: the calling
`shared_layer` is the only reader of the shards, `forget_layers` empties the sharing.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from sldb.store.edge_index.store_layer import StoreLayer
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

_LAYERS = register_process_cache("store.edge_index.shared_layers._LAYERS", BoundedCache(max_entries=32))


def shared_layer(path: Path, name: str | None, exclude_tags: frozenset[str], qualify: Callable) -> StoreLayer:
    """The shared layer for `(path, name, exclude_tags)`, creating it on first use."""
    key = (str(path), name, exclude_tags)
    if key not in _LAYERS:
        _LAYERS[key] = StoreLayer(path, name, exclude_tags, qualify)
    return _LAYERS[key]


def forget_layers() -> None:
    _LAYERS.clear()
