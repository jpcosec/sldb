"""`install_package`: a package's declaration merged into a store, then built — with the report.

The merge is over `.sldb/store.yaml` (the store's declared source): models and predicates
join by name, folders and includes and tag declarations join, seeds join by path. A model
another `model_ref` already owns, or a predicate another declaration already defines
differently, is a conflict and nothing is written. A seed path the package declares anew
is an *update*: the entry is replaced (reported) and the scaffold's `managed` mode
rewrites the file, `if_missing` keeps it. When the package seeds tracked `RuleDoc`
documents, the install registers `RuleDoc` itself, as it seeds the builtin relation
types, so the seeded rules run from this one call.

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

from sldb.stores.init_relations import init_relations
from sldb.stores.packages.install_report import absorb_scaffold, planned_report, report_changed
from sldb.stores.packages.package_merge import merge_package
from sldb.stores.packages.package_declaration import PackageDeclaration
from sldb.stores.packages.package_declared_models import generate_declared_models, repointed, without_models
from sldb.stores.packages.package_install_report import PackageInstallReport
from sldb.stores.build_store import build_store
from sldb.stores.declare_store import declare_store
from sldb.stores.init_store import init_store
from sldb.stores.store_declaration import StoreDeclaration, declaration_path, load_declaration, save_declaration
from sldb.store.layout import store_exists


def install_package(store: str | Path, declaration: PackageDeclaration, *, apply: bool = True, sync_notation_fn=None) -> PackageInstallReport:
    """Install `declaration` in the store at `store` (its project root or `.sldb` directory).

    Raises:
        ValueError: The declaration conflicts with what the store already declares
            (a model under another reference, a predicate defined otherwise).
    """
    root, store_path, current = _current(store)
    merged, added, present, seeds_updated = merge_package(current, declaration)
    report = planned_report(declaration, current, added, present, seeds_updated, apply)
    if not apply:
        report.changed = any(added.values()) or bool(report.seeds_added or seeds_updated or report.models_repointed)
        return report
    _ensure_store(root, store_path)
    save_declaration(store_path, _with_declared(merged, store_path, root, declaration))
    _apply(report, store_path, root, declaration, sync_notation_fn)
    return report


def _apply(report: PackageInstallReport, store_path: Path, root: Path, declaration: PackageDeclaration, sync_notation_fn=None) -> None:
    """Build the store over the saved declaration and record in `report` what the build did."""
    built = build_store(store_path)
    absorb_scaffold(report, built)
    report.build = built
    relations = init_relations(store_path)
    report.relation_types_seeded = sorted({*relations.types_written, *relations.types_updated})
    report.notations_synced = _sync_notations(store_path, root, declaration, sync_notation_fn)
    report.changed = report_changed(report, built)


def _with_declared(merged: StoreDeclaration, store_path: Path, root: Path, declaration: PackageDeclaration) -> StoreDeclaration:
    """`merged` with the package's declared models, generated now and joined as package models."""
    if not declaration.declared_models:
        return merged
    generated = PackageDeclaration(name=declaration.name, models=generate_declared_models(store_path, root, declaration))
    return merge_package(without_models(merged, repointed(declaration, merged)), generated)[0]


def _sync_notations(store_path: Path, root: Path, declaration: PackageDeclaration, sync_notation_fn=None) -> list[str]:
    """Synchronize each declared notation through `sync_notation_fn` (injected by the caller
    that sits above `views`); without one, no notation is synced."""
    if not declaration.notations or sync_notation_fn is None:
        return []
    return [sync_notation_fn(store_path, notation, pythonpath=str(root)).notation for notation in declaration.notations]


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
