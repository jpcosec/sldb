"""`prune_missing_includes`: take the declared paths whose file is gone out of `.sldb/store.yaml`.

A path listed in an `include` rule's `paths` whose file was deleted (retired outside
`sldb`, so `docs untrack` never saw it) makes `stores build` fail with `missing` and
leaves no operation to remove just that line: `docs untrack` needs a tracked document
and `stores declare --write` rewrites the whole declaration from the index. This drops
exactly those entries (and a rule left empty) and writes the declaration back; glob
rules are untouched, since a glob that matches nothing declares nothing.

Without `apply` nothing is written: the paths that would go come back as the report.

`prune_missing_documents` is the same surgery for a built store, as `stores build`
drives it: a document still registered whose Markdown was deleted outside sldb (a
closeout in another checkout, a pull) also leaves the index, not just the declaration.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.apply_declaration import missing_declared
from sldb.store.layout import store_exists
from sldb.stores.declared_includes import tracked_rows
from sldb.stores.declared_store import declared_store
from sldb.stores.include_losers import _forget as _forget_row
from sldb.stores.store_declaration import StoreDeclaration, declaration_path, load_declaration, save_declaration


def prune_missing_includes(store: str | Path | None = None, *, apply: bool = False) -> dict[str, Any]:
    """The `include.paths` entries naming a file that does not exist, removed from the declaration.

    Args:
        store: The store (`.sldb` directory or its project) or None for the nearest declared one.
        apply: Write the declaration without those entries; without it, report only.

    Returns:
        `{"pruned": [...], "applied": bool}`: the project-relative paths removed (or that
        an applied run would remove), sorted.
    """
    store_path, root = declared_store(store)
    declaration = load_declaration(store_path)
    pruned = missing_declared(root, declaration)
    if apply and pruned:
        _prune(declaration, set(pruned))
        save_declaration(store_path, declaration)
    return {"pruned": pruned, "applied": apply}


def prune_candidates(store_path: Path, root: Path, declaration: StoreDeclaration) -> list[str]:
    """Paths a build would prune: registered documents with no file, plus declared paths with none."""
    tracked = {path for _, path, _ in _gone_rows(store_path, root)} if store_exists(store_path) else set()
    return sorted(tracked | set(missing_declared(root, declaration)))


def prune_missing_documents(store_path: Path, root: Path, declaration: StoreDeclaration) -> list[str]:
    """Untrack each registered document whose file is gone and prune its declared paths; return them."""
    rows = _gone_rows(store_path, root)
    pruned = sorted({path for _, path, _ in rows} | set(missing_declared(root, declaration)))
    for model, _path, name in rows:
        _forget_row(store_path, root, model, name, str(root))
    _prune_declaration(store_path, root, declaration)
    return pruned


def _gone_rows(store_path: Path, root: Path) -> list[tuple[str, str, str]]:
    """Tracked `(model, path, name)` rows whose Markdown is not on disk."""
    return [(model, path, name) for model, path, name in tracked_rows(store_path, root) if not (root / path).is_file()]


def _prune_declaration(store_path: Path, root: Path, declaration: StoreDeclaration) -> None:
    """Drop the gone `paths` entries from the declaration and write it back, when any went."""
    gone = missing_declared(root, declaration)
    if gone and declaration_path(store_path).is_file():
        _prune(declaration, set(gone))
        save_declaration(store_path, declaration)


def _prune(declaration: StoreDeclaration, gone: set[str]) -> None:
    """Drop every `paths` entry naming a gone file; a rule left empty goes too."""
    for rule in declaration.include:
        if "paths" in rule:
            rule["paths"] = [entry for entry in rule["paths"] if (entry if isinstance(entry, str) else entry["path"]) not in gone]
    declaration.include = [rule for rule in declaration.include if "paths" not in rule or rule["paths"]]
