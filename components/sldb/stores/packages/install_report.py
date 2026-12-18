"""The report `install_package` returns: what a package adds, finds present or updates before
anything is written (`planned_report`), what the build scaffolded (`absorb_scaffold`) and
whether the install changed anything (`report_changed`)."""

from __future__ import annotations

from typing import Any

from sldb.stores.packages.package_declaration import PackageDeclaration
from sldb.stores.packages.package_declared_models import repointed
from sldb.stores.packages.package_install_report import PackageInstallReport


def planned_report(declaration: PackageDeclaration, current: Any, added: dict, present: dict, seeds_updated: list[str], apply: bool) -> PackageInstallReport:
    """What installing `declaration` over `current` adds, finds present or updates, before anything is written."""
    seeds_added, seeds_present = _seed_lists(declaration, current, seeds_updated)
    return PackageInstallReport(
        package=declaration.name, applied=apply, changed=False, seeds_updated=seeds_updated,
        seeds_added=seeds_added, seeds_present=seeds_present,
        models_added=added["models"] + _declared(declaration, current, False), models_present=present["models"] + _declared(declaration, current, True),
        models_repointed=repointed(declaration, current), predicates_added=added["predicates"], predicates_present=present["predicates"],
        includes_added=added["include"], includes_present=present["include"],
        tag_namespaces_added=added["tag_namespaces"], tag_namespaces_present=present["tag_namespaces"],
        tag_models_added=added["tag_models"], tag_models_present=present["tag_models"],
    )


def _declared(declaration: PackageDeclaration, current: Any, present: bool) -> list[str]:
    """The models the package declares as data that the store already registers (`present`) or not."""
    have = {m.get("name") for m in current.models} - set(repointed(declaration, current))
    return [m.name for m in declaration.declared_models if (m.name in have) == present]


def _seed_lists(declaration: PackageDeclaration, current: Any, seeds_updated: list[str]) -> tuple[list[str], list[str]]:
    """`(added, present)`: the declared folders and seed files the store lacks, and the ones it
    already has unchanged."""
    current_seeds = {s.path for s in current.seeds}
    added = [f for f in declaration.folders if f not in current.folders] + [s.path for s in declaration.seeds if s.path not in current_seeds]
    present = [f for f in declaration.folders if f in current.folders] + [
        s.path for s in declaration.seeds if s.path in current_seeds and s.path not in seeds_updated
    ]
    return added, present


def report_changed(report: PackageInstallReport, built: dict[str, Any]) -> bool:
    """Whether the install changed anything: the declaration, the files or the store's index."""
    scaffold = built.get("scaffold") or {}
    return bool(
        report.models_added or report.models_repointed or report.predicates_added or report.seeds_added or report.seeds_updated or report.seeds_conflicts
        or report.includes_added or report.tag_namespaces_added or report.tag_models_added
        or built.get("links") or built.get("tracked") or scaffold.get("created")
        or scaffold.get("rewritten") or report.notations_synced or report.relation_types_seeded
    )


def absorb_scaffold(report: PackageInstallReport, built: dict[str, Any]) -> None:
    """The build's scaffold outcomes refine the seed lists: a `created` path is added even
    when the declaration already named it (a re-install after deleting the file)."""
    scaffold = built.get("scaffold") or {}
    created = set(scaffold.get("created") or [])
    report.seeds_added = sorted({*report.seeds_added, *created})
    report.seeds_present = [p for p in report.seeds_present if p not in created]
    report.seeds_conflicts = list(scaffold.get("conflicts") or [])
