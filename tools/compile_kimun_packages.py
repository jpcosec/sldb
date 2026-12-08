"""Compile SLDB's 15 builtin `StructuredNLDoc` models into Ring 1 `kimun/packages/sldb/models`."""

from __future__ import annotations

import importlib
import inspect
import json
import pkgutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"

if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

import sldb.models as sldb_models_pkg  # noqa: E402
from sldb.models import StructuredNLDoc  # noqa: E402
from sldb.models.kimun_compiler import (  # noqa: E402
    CompiledPackage,
    compile_models_to_package,
    write_compiled_package,
)


def discover_sldb_builtin_models() -> list[type[StructuredNLDoc]]:
    """Discover all builtin `StructuredNLDoc` subclasses under `sldb.models.*`."""
    classes: set[type[StructuredNLDoc]] = set()
    for mod_info in pkgutil.walk_packages(sldb_models_pkg.__path__, prefix="sldb.models."):
        mod = importlib.import_module(mod_info.name)
        for _name, obj in vars(mod).items():
            if (
                inspect.isclass(obj)
                and issubclass(obj, StructuredNLDoc)
                and obj is not StructuredNLDoc
                and obj.__module__.startswith("sldb.models")
            ):
                classes.add(obj)
    return sorted(classes, key=lambda c: c.__name__)


def compile_sldb_models_onto() -> CompiledPackage:
    """Compile all builtin `sldb.models` classes into deterministic Ring 1 `sldb/models`."""
    return compile_models_to_package(
        discover_sldb_builtin_models(),
        pkg_id="sldb/models",
        context="sldb.models",
        version="0.1.0",
        iri="urn:kimun:pkg:sldb:models:",
        default_prefix="sldb-models",
    )


def main() -> None:
    """Materialize `kimun/packages/sldb/models` cleanly."""
    pkg = compile_sldb_models_onto()
    out_dir = REPO_ROOT / "kimun" / "packages" / "sldb" / "models"
    write_compiled_package(pkg, out_dir)
    print(
        json.dumps(
            {
                "pkg_id": pkg.pkg_id,
                "models": len(pkg.models),
                "sha256": pkg.sha256,
                "lost": len(pkg.lost),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
