"""Explicit discovery and reconciliation for a store catalog."""
from __future__ import annotations

from pathlib import Path

from sldb.store.io import load_store_index, save_store_index
from sldb.store.layout import project_root, store_exists
from sldb.store.models import StoreEntry


def reconcile_catalog(catalog: Path, search_root: Path, apply: bool) -> dict:
    """Compare an explicit subtree with a catalog; mutate only with apply, and only the entries
    under that subtree and the stale ones: a live store registered elsewhere stays."""
    index = load_store_index(catalog)
    found = _found_stores(search_root, catalog)
    registered = _registered_stores(catalog, index.stores)
    report = _report(found, registered)
    if apply:
        root = search_root.resolve()
        kept = [e for e in index.stores if not _entry_path(catalog, e).is_relative_to(root) and store_exists(_entry_path(catalog, e))]
        index.stores = kept + _entries(found)
        save_store_index(catalog, index)
    return report


def _found_stores(root: Path, catalog: Path) -> list[Path]:
    return sorted({path.resolve() for path in root.rglob(".sldb") if path.resolve() != catalog.resolve() and store_exists(path)})


def _registered_stores(catalog: Path, entries: list[StoreEntry]) -> set[Path]:
    return {_entry_path(catalog, entry) for entry in entries}


def _entry_path(catalog: Path, entry: StoreEntry) -> Path:
    return (Path(entry.path) if Path(entry.path).is_absolute() else project_root(catalog) / entry.path).resolve()


def _report(found: list[Path], registered: set[Path]) -> dict:
    current = set(found)
    return {"discovered": [str(path) for path in found], "missing": [str(path) for path in sorted(current - registered)],
            "stale": [str(path) for path in sorted(path for path in registered if not store_exists(path))]}


def _entries(found: list[Path]) -> list[StoreEntry]:
    return [StoreEntry(name=path.parent.name, path=str(path)) for path in found]
