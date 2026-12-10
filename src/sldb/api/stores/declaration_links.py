"""Keep `.sldb/store.yaml` true when a store is linked or unlinked or a predicate changes
through the API, as `declaration_sync` does for models and documents: since the index is
derived (2026-12-07), what only the index held was lost with it."""

from __future__ import annotations

from pathlib import Path

from sldb.api.stores.store_declaration import declaration_path, load_declaration, save_declaration


def declare_link(store_path: Path, name: str, path: str | None) -> None:
    """Put the link `name` in the declaration at `path`, or drop it when `path` is None: since
    the index is derived (2026-12-07), a link only the index held was lost with it."""
    if not declaration_path(store_path).is_file():
        return
    declaration = load_declaration(store_path)
    links = _with_link(declaration.links, name, path)
    if links != declaration.links:
        declaration.links = links
        save_declaration(store_path, declaration)


def _with_link(links: list[dict], name: str, path: str | None) -> list[dict]:
    """`links` with `name` at `path` in its own place (a new one goes last), or without it."""
    if path is None:
        return [link for link in links if link.get("name") != name]
    if any(link.get("name") == name for link in links):
        return [{**link, "path": path} if link.get("name") == name else link for link in links]
    return [*links, {"name": name, "path": path}]


def declare_predicates(store_path: Path, predicates) -> None:
    """Make the declaration's predicates the store's (`PredicateEntry` list)."""
    if not declaration_path(store_path).is_file():
        return
    declaration = load_declaration(store_path)
    wanted = {e.name: {"axis": e.axis, "description": e.description} for e in predicates}
    if wanted != declaration.predicates:
        declaration.predicates = wanted
        save_declaration(store_path, declaration)
