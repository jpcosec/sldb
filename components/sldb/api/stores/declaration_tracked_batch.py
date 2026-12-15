"""Declaring a whole batch of tracked files at once (`declaration_sync`): one load of
the declaration, one expansion of its rules and one save for the batch."""
from __future__ import annotations

from pathlib import Path

from sldb.api.stores.declared_files import declared_files
from sldb.api.stores.include_resolution import store_bases
from sldb.api.stores.store_declaration import declaration_path, load_declaration, save_declaration


def declare_tracked_many(store_path: Path, root: Path, rows: list[tuple[str, str | None, str]]) -> None:
    """`declare_tracked` for a whole batch: one load, one expansion and one save instead of
    all three per document (a declaration naming thousands of files made a per-document
    declaration quadratic in the batch)."""
    if not declaration_path(store_path).is_file():
        return
    declaration, fresh = _load_fresh(store_path, root, rows)
    if declaration is None or not fresh:
        return
    _append_all(declaration, fresh)
    save_declaration(store_path, declaration)


def _load_fresh(store_path, root, rows):
    pending = [(model, path, name) for model, path, name in rows if path is not None]
    if not pending:
        return None, []
    declaration = load_declaration(store_path)
    declared = set(declared_files(root, declaration, store_bases(store_path)))
    return declaration, [row for row in pending if row not in declared]


def _append_all(declaration, fresh) -> None:
    for model, path, name in fresh:
        append_declared_path(declaration, model, path, name)


def append_declared_path(declaration, model: str, path: str, name: str) -> None:
    path_rule(declaration, model)["paths"].append(declared_entry(path, name))


def declared_entry(path: str, name: str):
    return path if Path(path).stem == name else {"path": path, "name": name}


def path_rule(declaration, model: str) -> dict:
    """The model's path-list rule, created at the end when it has none."""
    rule = next((r for r in declaration.include if r.get("model") == model and "paths" in r), None)
    if rule is None:
        declaration.include.append(rule := {"model": model, "paths": []})
    return rule
