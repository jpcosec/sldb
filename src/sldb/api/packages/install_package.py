"""`install_package`: a package's declaration merged into a store, then built — with the report.

The merge is over `.sldb/store.yaml` (the store's declared source): models and predicates
join by name, folders join, seeds join by path. A model another `model_ref` already owns,
or a predicate another declaration already defines differently, is a conflict and nothing
is written. A seed path the package declares anew is an *update*: the entry is replaced
(reported) and the scaffold's `managed` mode rewrites the file, `if_missing` keeps it.

On a project with no store yet the install creates one (`init_store`) — "a new store with
a plugin's models and seeds, using only the sldb command". A second install of the same
declaration changes nothing and reports it all as present. Notations synchronize after
the build, when their models are registered. The builtin relation types (and their
predicates) belong to sldb, so the install seeds them itself (`init_relations`): a package
never declares them. Without `apply`, nothing is written — not even a new store — and the
report says what would change.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.edges.init_relations import init_relations
from sldb.api.packages.package_declaration import PackageDeclaration
from sldb.api.packages.package_install_report import PackageInstallReport
from sldb.api.stores.build_store import build_store
from sldb.api.stores.declare_store import declare_store
from sldb.api.stores.init_store import init_store
from sldb.api.stores.seed import Seed
from sldb.api.stores.store_declaration import StoreDeclaration, declaration_path, load_declaration, save_declaration
from sldb.store.layout import store_exists


def install_package(store: str | Path, declaration: PackageDeclaration, *, apply: bool = True) -> PackageInstallReport:
    """Install `declaration` in the store at `store` (its project root or `.sldb` directory).

    Raises:
        ValueError: The declaration conflicts with what the store already declares
            (a model under another reference, a predicate defined otherwise).
    """
    root, store_path, current = _current(store)
    merged, added, present, seeds_updated = _merge(current, declaration)
    report = PackageInstallReport(
        package=declaration.name,
        applied=apply,
        changed=False,
        models_added=added["models"],
        models_present=present["models"],
        predicates_added=added["predicates"],
        predicates_present=present["predicates"],
        seeds_updated=seeds_updated,
        seeds_added=[folder for folder in declaration.folders if folder not in current.folders]
        + [seed.path for seed in declaration.seeds if seed.path not in {s.path for s in current.seeds}],
    )
    report.seeds_present = [folder for folder in declaration.folders if folder in current.folders] + [
        seed.path for seed in declaration.seeds if seed.path in {s.path for s in current.seeds} and seed.path not in seeds_updated
    ]
    if not apply:
        report.changed = bool(added["models"] or added["predicates"] or report.seeds_added or seeds_updated)
        return report
    _ensure_store(root, store_path)
    save_declaration(store_path, merged)
    built = build_store(store_path)
    _absorb_scaffold(report, built)
    report.build = built
    relations = init_relations(store_path)
    report.relation_types_seeded = sorted({*relations.types_written, *relations.types_updated})
    report.notations_synced = _sync_notations(store_path, root, declaration)
    report.changed = bool(
        report.models_added or report.predicates_added or report.seeds_added or seeds_updated or report.seeds_conflicts
        or built.get("links") or built.get("tracked") or (built.get("scaffold") or {}).get("created")
        or (built.get("scaffold") or {}).get("rewritten") or report.notations_synced or report.relation_types_seeded
    )
    return report


def _absorb_scaffold(report: PackageInstallReport, built: dict[str, Any]) -> None:
    """The build's scaffold outcomes refine the seed lists: a `created` path is added even
    when the declaration already named it (a re-install after deleting the file)."""
    scaffold = built.get("scaffold") or {}
    created = set(scaffold.get("created") or [])
    report.seeds_added = sorted({*report.seeds_added, *created})
    report.seeds_present = [p for p in report.seeds_present if p not in created]
    report.seeds_conflicts = list(scaffold.get("conflicts") or [])


def _sync_notations(store_path: Path, root: Path, declaration: PackageDeclaration) -> list[str]:
    """Synchronize each declared notation; the name synced is the notation's own."""
    if not declaration.notations:
        return []
    from sldb.api.notations.notation_sync import sync_notation

    synced = []
    for notation in declaration.notations:
        synced.append(sync_notation(store_path, notation, pythonpath=str(root)).notation)
    return synced


def _merge(current: StoreDeclaration, declaration: PackageDeclaration) -> tuple[StoreDeclaration, dict[str, list[str]], dict[str, list[str]], list[str]]:
    """`declaration` over `current`, or the conflict that stops it, before anything is written."""
    added: dict[str, list[str]] = {"models": [], "predicates": []}
    present: dict[str, list[str]] = {"models": [], "predicates": []}
    merged = current.model_copy(deep=True)
    by_name = {m.get("name"): m for m in merged.models}
    for model in declaration.models:
        existing = by_name.get(model.name)
        if existing is not None:
            if existing.get("model_ref") != model.ref:
                raise ValueError(
                    f"package {declaration.name!r}: model {model.name!r} is already declared with model_ref "
                    f"{existing.get('model_ref')!r}, not {model.ref!r}; remove it first (`sldb models remove {model.name}`)"
                )
            present["models"].append(model.name)
            continue
        entry: dict[str, Any] = {"name": model.name, "model_ref": model.ref}
        if model.canonical:
            entry["canonical"] = True
        merged.models.append(entry)
        added["models"].append(model.name)
    for name, spec in declaration.predicates.items():
        existing = merged.predicates.get(name)
        if existing is not None:
            if existing.get("axis") != spec.get("axis") or existing.get("description", "") != spec.get("description", ""):
                raise ValueError(f"package {declaration.name!r}: predicate {name!r} is already declared differently in the store")
            present["predicates"].append(name)
            continue
        merged.predicates[name] = dict(spec)
        added["predicates"].append(name)
    for folder in declaration.folders:
        if folder not in merged.folders:
            merged.folders.append(folder)
    seeds_updated: list[str] = []
    by_path = {seed.path: seed for seed in merged.seeds}
    for seed in declaration.seeds:
        existing = by_path.get(seed.path)
        if existing is None:
            merged.seeds.append(seed.model_copy(deep=True))
        elif existing.model_dump(exclude_none=True) != seed.model_dump(exclude_none=True):
            merged.seeds[merged.seeds.index(existing)] = seed.model_copy(deep=True)
            seeds_updated.append(seed.path)
    return merged, added, present, seeds_updated


def _current(store: str | Path) -> tuple[Path, Path, StoreDeclaration]:
    """`(project root, store path, declaration)` of `store`: a new project declares empty."""
    given = Path(store)
    root = given.resolve().parent if given.name == ".sldb" else given.resolve()
    store_path = root / ".sldb"
    if declaration_path(store_path).is_file():
        return root, store_path, load_declaration(store_path)
    return root, store_path, StoreDeclaration()


def _ensure_store(root: Path, store_path: Path) -> None:
    """Create the store when absent; adopt an undeclared index as its declaration."""
    if declaration_path(store_path).is_file():
        return
    if store_exists(store_path):
        save_declaration(store_path, declare_store(store_path, root))
        return
    init_store(root)
