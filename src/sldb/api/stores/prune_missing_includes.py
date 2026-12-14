"""`prune_missing_includes`: take the declared paths whose file is gone out of `.sldb/store.yaml`.

A path listed in an `include` rule's `paths` whose file was deleted (retired outside
`sldb`, so `docs untrack` never saw it) makes `stores build` fail with `missing` and
leaves no operation to remove just that line: `docs untrack` needs a tracked document
and `stores declare --write` rewrites the whole declaration from the index. This drops
exactly those entries (and a rule left empty) and writes the declaration back; glob
rules are untouched, since a glob that matches nothing declares nothing.

Without `apply` nothing is written: the paths that would go come back as the report.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.stores.apply_declaration import missing_declared
from sldb.api.stores.declared_store import declared_store
from sldb.api.stores.store_declaration import StoreDeclaration, load_declaration, save_declaration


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


def _prune(declaration: StoreDeclaration, gone: set[str]) -> None:
    """Drop every `paths` entry naming a gone file; a rule left empty goes too."""
    for rule in declaration.include:
        if "paths" in rule:
            rule["paths"] = [entry for entry in rule["paths"] if (entry if isinstance(entry, str) else entry["path"]) not in gone]
    declaration.include = [rule for rule in declaration.include if "paths" not in rule or rule["paths"]]
