"""A store read with its linked stores: every direct link once, by canonical path.

`query._linked_stores` (kept there as an alias) named the links of one store;
`load_federated_documents` walks them safely across cycles.
"""

from __future__ import annotations

from pathlib import Path

from sldb.store.io import load_store_index
from sldb.store.layout import project_root, store_exists


def linked_stores(store_path: Path) -> list[tuple[Path, str]]:
    """`(resolved path, link name)` of each store `store_path` links that exists."""
    from sldb.store.link_path import resolve_link

    root = project_root(store_path)
    found = [(resolve_link(root, entry.name, entry.path), entry.name) for entry in load_store_index(store_path).stores]
    return [(path, name) for path, name in found if store_exists(path)]


def load_federated_documents(store_path: Path, load_one) -> list:
    """Traverse explicit links once per canonical store, safely across cycles."""
    documents: list = []
    pending: list[tuple[Path, str]] = [(store_path.resolve(), "local")]
    visited: set[Path] = set()
    while pending:
        _visit_federated_store(pending.pop(0), pending, visited, documents, load_one)
    return documents


def _visit_federated_store(item, pending, visited, documents, load_one) -> None:
    current, name = item
    if current in visited or not store_exists(current):
        return
    visited.add(current)
    documents.extend(load_one(current, name))
    pending.extend(linked_stores(current))
