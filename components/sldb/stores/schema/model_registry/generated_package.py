"""The package `models create` and a package's `declared_models` generate into: one name in
every project (`sldb_generated`), so a process that reads two stores (the MCP, a workspace over
several desks, a test session) would keep the first project's package in `sys.modules` and
miss the second's models. Before a generated model is imported, a package loaded from another
project is dropped so it imports from the one asked for; classes already resolved stay valid."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

GENERATED_PACKAGE = "sldb_generated"


def fresh_generated_package(module_name: str, pythonpath: str | None) -> None:
    """Drop a loaded `sldb_generated` that is not the one under `pythonpath`, and put that path first."""
    if pythonpath and module_name.split(".", 1)[0] == GENERATED_PACKAGE and _foreign(pythonpath):
        for name in [n for n in sys.modules if n == GENERATED_PACKAGE or n.startswith(GENERATED_PACKAGE + ".")]:
            del sys.modules[name]
        if pythonpath in sys.path:  # an earlier project's path may sit ahead of it
            sys.path.remove(pythonpath)
        sys.path.insert(0, pythonpath)
        importlib.invalidate_caches()


def _foreign(pythonpath: str) -> bool:
    """Whether the loaded generated package comes from another project than `pythonpath`'s."""
    loaded, wanted = sys.modules.get(GENERATED_PACKAGE), Path(pythonpath, GENERATED_PACKAGE, "__init__.py")
    return loaded is not None and wanted.is_file() and Path(getattr(loaded, "__file__", "") or "").resolve() != wanted.resolve()
