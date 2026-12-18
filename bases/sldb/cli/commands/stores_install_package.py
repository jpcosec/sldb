"""`sldb stores install-package PACKAGE [--apply]`: install a consumer package's declaration.

`PACKAGE` is an installed `sldb.plugins` entry point name, a `module:function` spec, or a
YAML/JSON declaration file. Without `--apply` nothing is written — not even a new store —
and the report says what would change. Exit 1 when a seed path is in conflict, 2 when the
declaration conflicts with the store's (reported on stderr, nothing written).
"""

from __future__ import annotations

import sys
from typing import Any

from sldb.stores.packages.declaration_source import resolve_declaration
from sldb.api.install_package import install_package
from sldb.cli.output_format import emit


def install_package_command(args: Any) -> int:
    store = getattr(args, "store", None) or "."
    try:
        declaration = resolve_declaration(args.package)
        report = install_package(store, declaration, apply=args.apply)
    except (ValueError, FileNotFoundError) as exc:
        print(f"stores install-package: {exc}", file=sys.stderr)
        return 2
    emit(report.model_dump(), args.format, _summary(report))
    return 1 if report.seeds_conflicts else 0


#: (label, report attribute) of each count the summary line reports.
_COUNT_FIELDS = (
    ("models added", "models_added"),
    ("models present", "models_present"),
    ("models repointed", "models_repointed"),
    ("predicates added", "predicates_added"),
    ("predicates present", "predicates_present"),
    ("includes added", "includes_added"),
    ("tag namespaces added", "tag_namespaces_added"),
    ("tag models added", "tag_models_added"),
    ("seeds added", "seeds_added"),
    ("seeds updated", "seeds_updated"),
    ("seeds present", "seeds_present"),
    ("notations synced", "notations_synced"),
)


def _summary(report: Any) -> str:
    verb = "installed" if report.applied else "install pending"
    counts = ", ".join(f"{label}: {len(getattr(report, attr))}" for label, attr in _COUNT_FIELDS)
    conflicts = f"\nconflicts: {', '.join(report.seeds_conflicts)}" if report.seeds_conflicts else ""
    return f"{verb} {report.package}: {counts}{conflicts}"
