"""A process cache with a hard LRU bound, globally and per store.

Eviction only drops a recomputable entry, so a long-lived process that opens
many stores keeps at most the most recently used entries instead of every
store it ever saw.
"""

from __future__ import annotations

from collections import OrderedDict
from pathlib import Path
from typing import Any, Callable, Hashable


def _first_path(value: Any) -> Hashable | None:
    """The first path-like piece of a cache key, which names its store in most caches."""
    if isinstance(value, (str, Path)):
        return str(value)
    if isinstance(value, (tuple, list, frozenset, set)):
        for piece in value:
            found = _first_path(piece)
            if found is not None:
                return found
    return None


class BoundedCache(OrderedDict):
    """An LRU mapping: reads and writes refresh an entry, insertions evict the oldest.

    The per-store bound keeps each store's keys in its own LRU order, so an insertion
    costs O(1) and only a store over its bound is trimmed (a scan of every key per
    insertion made a 4000-document store quadratic)."""

    def __init__(self, max_entries: int | None = None, per_store: int | None = None, store_of: Callable[[Any], Hashable | None] | None = None) -> None:
        super().__init__()
        self.max_entries, self.per_store = max_entries, per_store
        self.store_of = store_of or _first_path
        self._stores: dict[Hashable, OrderedDict] = {}

    def __setitem__(self, key: Any, value: Any) -> None:
        super().__setitem__(key, value)
        self.move_to_end(key)
        self._touch(key)
        self._trim_global()
        self._trim_store(key)

    def get(self, key: Any, default: Any = None) -> Any:
        if key in self:
            self.move_to_end(key)
            self._touch(key)
        return super().get(key, default)

    def setdefault(self, key: Any, default: Any = None) -> Any:
        if key not in self:
            self[key] = default
        return self[key]

    def clear(self) -> None:
        super().clear()
        self._stores.clear()

    def _touch(self, key: Any) -> None:
        store = self.store_of(key) if self.per_store is not None else None
        if store is not None:
            self._stores.setdefault(store, OrderedDict())[key] = None
            self._stores[store].move_to_end(key)

    def _trim_global(self) -> None:
        if self.max_entries is None:
            return
        while len(self) > self.max_entries:
            self.popitem(last=False)

    def _trim_store(self, key: Any) -> None:
        store = self.store_of(key) if self.per_store is not None else None
        mine = self._stores.get(store) if store is not None else None
        if mine is None or len(mine) <= self.per_store:
            return
        for gone in [k for k in mine if k not in self]:
            del mine[gone]
        while len(mine) > self.per_store:
            self.pop(mine.popitem(last=False)[0], None)
