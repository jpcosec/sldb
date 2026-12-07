"""`build_store`: the store made to match its declaration, in one report. Links, models,
predicates, the declared files, the generators, the indexes, then what the declaration misses
(`undeclared`, `missing`), and last the scaffold of folders and seeds (`scaffold`).

Generators are sldb commands and `sldb.api` does not import `sldb.cli`, so the caller hands
them in as `generate(store, root, declaration) -> list[str]`; without it none runs."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from sldb.api.documents.on_write_gate import deferring_errors
from sldb.api.stores.index_build import building
from sldb.store.io import index_db
from sldb.api.stores.include_resolution import conflict_finding, include_conflicts
from sldb.api.stores.apply_declaration import apply_includes, apply_links, apply_models, apply_predicates, missing_declared, missing_links, undeclared
from sldb.api.stores.scaffold_store import scaffold_store
from sldb.api.stores.store_declaration import StoreDeclaration, declared_store, load_declaration
from sldb.api.stores.store_skeleton import write_empty_store
from sldb.api.stores.update_store_indexes import update_store_indexes
from sldb.store.disk_caches import drop_disk_caches
from sldb.store.layout import store_exists

Generate = Callable[[Path, Path, StoreDeclaration], list[str]]


def build_store(store: str | Path | None, *, apply: bool = True, generate: Generate | None = None) -> dict[str, Any]:
    """Apply the declaration to the store (created when absent) and report it.

    Args:
        store: The store (`.sldb` directory or its project) or None for the nearest declared one.
        apply: With it, the build; without it nothing is written: the write lists come back
            empty, `predicates_changed` false, and `scaffold`, `undeclared` and `missing` say
            what is pending.
        generate: Runs the declaration's generators, `(store, root, declaration) -> commands run`.

    Returns:
        `links`, `models`, `predicates_changed`, `tracked`, `generated`, `undeclared`,
        `missing`, `links_missing` (declared links whose store is absent, `{name, path}`: an
        alert, the build goes on), `scaffold` (`created`, `rewritten`, `present`, `conflicts`)
        `include_conflicts`: a path the include rules resolve to no single row, as a
        `store/include-conflict` error finding (`include_resolution`); that path is not tracked;
        and `rule_errors`: the `on_write` error findings of the files it tracked (each is
        tracked all the same: the index is built whole, then the failures are reported).
        Rows another rule beat are untracked by the index refresh (`include_losers`).
    """
    store_path, root = declared_store(store)
    declaration = load_declaration(store_path)
    if not apply:
        return _planned(store_path, root, declaration)
    return _built(store_path, root, declaration, generate)


def _built(store_path: Path, root: Path, declaration: StoreDeclaration, generate: Generate | None) -> dict[str, Any]:
    with building(store_path):  # the build below is the index's build: opening the store must not start another
        return _build_steps(store_path, root, declaration, generate)


def _build_steps(store_path: Path, root: Path, declaration: StoreDeclaration, generate: Generate | None) -> dict[str, Any]:
    if not index_db.has_store(store_path):
        write_empty_store(store_path, built=False)
    report = {"links": apply_links(store_path, root, declaration), "models": apply_models(store_path, root, declaration),
              "predicates_changed": apply_predicates(store_path, declaration)}
    report.update(_track(store_path, root, declaration, generate))
    update_store_indexes(store_path, str(root))
    drop_disk_caches(store_path)  # the build leaves the disk caches coherent: they are rebuilt from what it wrote
    report.update(_pending(store_path, root, declaration, apply=True))
    report["rule_errors"] = _still_broken(store_path, root, report.pop("rule_errors"))
    return report


def _still_broken(store_path: Path, root: Path, refused: list[Any]) -> list[dict[str, Any]]:
    """The error findings of the documents a rule refused while the build tracked them, read
    again over the whole index: one refused only because a file it needs came later is not."""
    from sldb.api.rules.rules_check import rules_check

    subjects = list(dict.fromkeys(f.subject for f in refused))
    return [f.as_dict() for subject in subjects for f in rules_check(store_path, subject, str(root)) if f.level == "error"]


def _track(store_path: Path, root: Path, declaration: StoreDeclaration, generate: Generate | None) -> dict[str, list]:
    """Sources first (generators read them), then what the generators wrote. A declared file that
    breaks an `on_write` rule is tracked all the same and its findings are `rule_errors`."""
    with deferring_errors() as findings:
        tracked = apply_includes(store_path, root, declaration)
        generated = generate(store_path, root, declaration) if generate is not None else []
        tracked += apply_includes(store_path, root, declaration)
    return {"tracked": tracked, "generated": generated, "rule_errors": findings}


def _planned(store_path: Path, root: Path, declaration: StoreDeclaration) -> dict[str, Any]:
    report: dict[str, Any] = {"links": [], "models": [], "predicates_changed": False, "tracked": [], "generated": []}
    report.update(_pending(store_path, root, declaration, apply=False))
    report["rule_errors"] = []
    return report


def _pending(store_path: Path, root: Path, declaration: StoreDeclaration, apply: bool) -> dict[str, Any]:
    missing = {"undeclared": undeclared(store_path, root, declaration) if store_exists(store_path) else [], "missing": missing_declared(root, declaration), "links_missing": missing_links(root, declaration)}
    return {**missing, "scaffold": scaffold_store(store_path, apply=apply).lists(), "include_conflicts": _conflicts(store_path, root)}


def _conflicts(store_path: Path, root: Path) -> list[dict]:
    """Paths the include rules resolve to no single row, as `store/include-conflict` errors."""
    return [conflict_finding(c).as_dict() for c in include_conflicts(store_path, root)]
