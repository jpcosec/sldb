"""`build_store`: the store made to match its declaration, in one report. Links, models,
predicates, the declared files, the generators, the indexes, then what the declaration misses
(`undeclared`, `missing`), and last the scaffold of folders and seeds (`scaffold`).

Generators are sldb commands and `sldb.api` does not import `sldb.cli`, so the caller hands
them in as `generate(store, root, declaration) -> list[str]`; without it none runs."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from sldb.stores.documents.on_write_gate import deferring_errors
from sldb.stores.index_build import building
from sldb.store.io import index_db
from sldb.stores.include_resolution import conflict_finding, include_conflicts
from sldb.stores.apply_declaration import apply_includes, apply_links, missing_declared, missing_links, undeclared
from sldb.stores.apply_declared_predicates import apply_predicates
from sldb.stores.apply_declared_models import apply_models, missing_models
from sldb.stores.scaffold_store import scaffold_store
from sldb.stores.store_declaration import StoreDeclaration, load_declaration
from sldb.stores.declared_store import declared_store
from sldb.stores.store_skeleton import write_empty_store
from sldb.stores.update_store_indexes import update_store_indexes
from sldb.store.disk_caches import drop_disk_caches
from sldb.store.layout import store_exists
from sldb.stores.build_rule_errors import new_rule_errors
from sldb.stores.prune_missing_includes import prune_candidates, prune_missing_documents

Generate = Callable[[Path, Path, StoreDeclaration], list[str]]


def build_store(store: str | Path | None, *, apply: bool = True, generate: Generate | None = None, pythonpath: str | None = None) -> dict[str, Any]:
    """Apply the declaration to the store (created when absent) and report it.

    Args:
        store: The store (`.sldb` directory or its project) or None for the nearest declared one.
        apply: With it, the build; without it nothing is written: the write lists come back
            empty, `predicates_changed` false, and `scaffold`, `undeclared`, `missing` and
            `pruned` say what is pending.
        generate: Runs the declaration's generators, `(store, root, declaration) -> commands run`.
        pythonpath: Directory to import the declared models from, ahead of the root each
            model's declared `path` implies (e.g. a project module in a subfolder).

    Returns:
        `links`, `models`, `predicates_changed`, `tracked`, `generated`, `undeclared`,
        `missing` (declared paths with no file after the build), `pruned` (gone paths dropped
        from the index and `include.paths`; the pending ones with `apply=False`), `links_missing` (declared links whose store is absent, `{name, path}`: an
        alert, the build goes on), `models_missing` (declared local models whose
        `model_ref` cannot be imported, `{name, model_ref}`: an alert, the build goes
        on without them), `scaffold` (`created`, `rewritten`, `present`, `conflicts`)
        `include_conflicts`: a path the include rules resolve to no single row, as a
        `store/include-conflict` error finding (`include_resolution`); that path is not tracked;
        and `rule_errors`: the `on_write` error findings of the files it tracked (each is
        tracked all the same: the index is built whole, then the failures are reported).
        Rows another rule beat are untracked by the index refresh (`include_losers`).
    """
    store_path, root = declared_store(store)
    declaration = load_declaration(store_path)
    if not apply:
        return _planned(store_path, root, declaration, pythonpath)
    return _built(store_path, root, declaration, generate, pythonpath)


def _built(store_path: Path, root: Path, declaration: StoreDeclaration, generate: Generate | None, pythonpath: str | None = None) -> dict[str, Any]:
    with building(store_path):  # the build below is the index's build: opening the store must not start another
        return _build_steps(store_path, root, declaration, generate, pythonpath)


def _tracked_into(report: dict[str, Any], tracked_info: dict[str, Any]) -> list[str]:
    """Merge what tracking reported into `report`; the paths it tracked for the first time."""
    new_paths = tracked_info.pop("_new_paths", [])
    tracked_info.pop("rule_errors", None)
    report.update(tracked_info)
    return new_paths


def _ensure_store(store_path: Path) -> None:
    if not index_db.has_store(store_path):
        write_empty_store(store_path, built=False)


def _build_steps(store_path: Path, root: Path, declaration: StoreDeclaration, generate: Generate | None, pythonpath: str | None = None) -> dict[str, Any]:
    _ensure_store(store_path)
    report = {"links": apply_links(store_path, root, declaration), "models": apply_models(store_path, root, declaration, pythonpath),
              "predicates_changed": apply_predicates(store_path, declaration)}
    new_paths = _tracked_into(report, _track(store_path, root, declaration, generate, pythonpath))
    update_store_indexes(store_path, pythonpath or str(root))
    pruned = prune_missing_documents(store_path, root, declaration)  # after the generators: a file they recreated is on disk again
    drop_disk_caches(store_path)  # legacy loose caches (composed/*.json, document rows) are gone; nothing composed is kept on disk
    report.update(_pending(store_path, root, declaration, apply=True, pruned=pruned, pythonpath=pythonpath))
    report["rule_errors"] = new_rule_errors(store_path, root, new_paths)
    return report


def _track(store_path: Path, root: Path, declaration: StoreDeclaration, generate: Generate | None, pythonpath: str | None = None) -> dict[str, list]:
    """Sources first (generators read them), then what the generators wrote."""
    with deferring_errors() as findings:
        tracked = apply_includes(store_path, root, declaration, defer_index=True)
        if generate is not None and tracked:
            update_store_indexes(store_path, pythonpath or str(root))
        generated = generate(store_path, root, declaration) if generate is not None else []
        tracked += apply_includes(store_path, root, declaration, defer_index=True)
    return {"tracked": tracked, "generated": generated, "rule_errors": findings, "_new_paths": tracked}


def _planned(store_path: Path, root: Path, declaration: StoreDeclaration, pythonpath: str | None = None) -> dict[str, Any]:
    report: dict[str, Any] = {"links": [], "models": [], "predicates_changed": False, "tracked": [], "generated": []}
    report.update(_pending(store_path, root, declaration, apply=False, pythonpath=pythonpath))
    report["rule_errors"] = []
    return report


def _pending(store_path: Path, root: Path, declaration: StoreDeclaration, apply: bool, pruned: list[str] | None = None, pythonpath: str | None = None) -> dict[str, Any]:
    missing = {"undeclared": undeclared(store_path, root, declaration) if store_exists(store_path) else [], "missing": missing_declared(root, declaration), "pruned": prune_candidates(store_path, root, declaration) if pruned is None else pruned, "links_missing": missing_links(root, declaration), "models_missing": missing_models(store_path, root, declaration, pythonpath)}
    return {**missing, "scaffold": scaffold_store(store_path, apply=apply).lists(), "include_conflicts": _conflicts(store_path, root)}


def _conflicts(store_path: Path, root: Path) -> list[dict]:
    """Paths the include rules resolve to no single row, as `store/include-conflict` errors."""
    return [conflict_finding(c).as_dict() for c in include_conflicts(store_path, root)]
