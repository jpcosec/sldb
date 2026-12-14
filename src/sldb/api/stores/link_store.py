"""Link one store into another so its documents can be read through the linking store."""

from __future__ import annotations

import os
from pathlib import Path

from sldb.api.stores.declaration_links import declare_link
from sldb.api.stores.linked_store import LinkedStore
from sldb.api.stores.open_store import open_store
from sldb.api.stores.unlink_store import drop_link
from sldb.store.io import load_store_index, save_store_index
from sldb.store.link_path import expand_link_path, kept_as_written
from sldb.store.models.store_entry import StoreEntry
from sldb.api.stores.link_checks import check_link_name, check_not_self, check_other_exists, check_store_linked


def link_store(store: str | Path | None, other_store: str | Path, name: str | None = None, replace: bool = False, *, raw: str | None = None) -> LinkedStore:
    """Record another store as linked into `store`.

    Args:
        store: The linking store (path, alias, or None to discover it).
        other_store: Path of the `.sldb` directory to link.
        name: Alias for the link; defaults to the name of the directory holding `other_store`.
        replace: Point a link already recorded under that name at `other_store` instead.
        raw: The path as the user wrote it. When it starts with `/`, `~` or `$` it is recorded
            as written (checks use its expansion); otherwise the link is relative to the root.

    Returns:
        The link as recorded in the store index.

    Raises:
        SLDBStoreError: When `other_store` is not a store or is the linking store itself, or
            the name is invalid, reserved (`local`) or already linked (and not `replace`).
    """
    location = open_store(store)
    other = Path(expand_link_path(raw) if raw is not None else other_store).resolve()
    check_other_exists(other)
    check_not_self(location.store_path, other)
    link_name = name or other.parent.name
    check_link_name(link_name)
    _drop_replaced(location.store_path, link_name, replace)
    path = record_store_link(location.store_path, location.project_root, other, link_name, raw=raw)
    _apply_declared_from(location.store_path, location.project_root, link_name)
    return LinkedStore(name=link_name, path=path)


def _apply_declared_from(store_path: Path, root: Path, link_name: str) -> None:
    """Inherit the declared models that come from `link_name` and track their declared files.

    A store opened while that link was absent skipped those models (`build/link-missing`);
    linking it now applies them and the declared includes, so repairing the link is enough
    and no separate `stores build` is needed.
    """
    from sldb.api.stores.apply_declaration import apply_includes  # apply_declaration imports this module
    from sldb.api.stores.apply_declared_models import apply_models
    from sldb.api.stores.store_declaration import declaration_path, load_declaration

    if not declaration_path(store_path).is_file():
        return
    declaration = load_declaration(store_path)
    registered = {m.name for m in load_store_index(store_path).models}
    if any(m.get("origin") == link_name and m["name"] not in registered for m in declaration.models):
        apply_models(store_path, root, declaration)
        apply_includes(store_path, root, declaration)


def record_store_link(sp: Path, root: Path, other: Path, name: str, *, raw: str | None = None) -> str:
    """Append a link entry to the store index without checking that `other` exists.

    Args:
        sp: The linking store's `.sldb` directory.
        root: The linking store's project root.
        other: Resolved `.sldb` directory being linked.
        name: Alias for the link.
        raw: The path as the user wrote it; kept unchanged if it starts with `/`, `~` or `$`.

    Returns:
        The path recorded: `raw` as written when it starts with `/`, `~` or `$`, otherwise
        relative to `root` so the link survives a checkout at another location.

    Raises:
        SLDBStoreError: When the name is already linked.
    """
    idx = load_store_index(sp)
    check_store_linked(idx, name)
    rel = raw if raw and kept_as_written(raw) else os.path.relpath(other, root)
    idx.stores.append(StoreEntry(name=name, path=rel))
    save_store_index(sp, idx)
    declare_link(sp, name, rel)
    return rel


def _drop_replaced(store_path: Path, link_name: str, replace: bool) -> None:
    """With `replace`, forget the link already recorded under `link_name`."""
    if replace and any(s.name == link_name for s in load_store_index(store_path).stores):
        drop_link(store_path, link_name)
