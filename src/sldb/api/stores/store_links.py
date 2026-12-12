"""The links a store records, each with the state of its target computed when asked.

The state is never persisted: a link whose target moved or was never cloned on this machine
is reported as `missing` or `not-a-store`, never raised and never hidden.
"""

from __future__ import annotations

from pathlib import Path

from sldb.store.io import load_store_index
from sldb.store.layout import project_root, store_exists
from sldb.store.link_path import resolve_link, resolve_link_path
from sldb.api.stores.store_declaration import declaration_path, load_declaration


def store_links(store_path: Path) -> list[dict[str, str]]:
    """Every direct link of the store, sorted by name.

    Args:
        store_path: The linking store's `.sldb` directory.

    Returns:
        One `{name, path, resolved, status, by}` per link (`by` is `path`, or `name` when the
        machine's catalog answered): `path` as recorded, `resolved` the
        absolute `.sldb` it points to on this machine (the recorded path, or the store the
        machine's catalog knows under that name when nothing is there), `status` one of `ok`, `missing` (no directory there)
        or `not-a-store` (a directory that holds no store).
    """
    root = project_root(store_path)
    entries = [(e.name, e.path) for e in load_store_index(store_path).stores]
    recorded = {name for name, _ in entries}
    # A declared link the build left unrecorded because its store is absent on this
    # machine is still a link of this store: name it (as missing) instead of hiding
    # it, so `stores list` shows what `stores add` has to repair.
    if declaration_path(store_path).is_file():
        entries += [(link["name"], link["path"]) for link in load_declaration(store_path).links if link["name"] not in recorded]
    return [_link_state(root, name, path) for name, path in sorted(entries)]


def find_link(store_path: Path, name: str) -> dict[str, str] | None:
    """The direct link recorded under `name`, with its state, or None when there is none."""
    return next((link for link in store_links(store_path) if link["name"] == name), None)


def _link_state(root: Path, name: str, path: str) -> dict[str, str]:
    resolved = resolve_link(root, name, path)
    status = "ok" if store_exists(resolved) else ("not-a-store" if resolved.exists() else "missing")
    by = "path" if resolved == resolve_link_path(root, path) else "name"
    return {"name": name, "path": path, "resolved": str(resolved), "status": status, "by": by}
