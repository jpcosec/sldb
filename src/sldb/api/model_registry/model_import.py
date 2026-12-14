"""Importing the module a model reference names: the import roots put ahead of `sys.path`, the
legacy module prefixes translated, and the dotted attribute walked (`resolve_model_ref`)."""

from __future__ import annotations

import sys
from importlib import import_module
from pathlib import Path
from typing import Any

from sldb.core.exceptions import SLDBModelError

LEGACY_MODULE_PREFIXES: tuple[tuple[str, str], ...] = (
    ("spec2viz.sldb_models", "sldb.models.notation_models"),
)


def setup_sys_path(pythonpath: str | None) -> None:
    """Put `pythonpath` (then the working directory) at the front of `sys.path`, once each."""
    search_paths = [str(Path.cwd().resolve())]
    if pythonpath:
        search_paths.insert(0, str(Path(pythonpath).resolve()))
    for path in reversed(search_paths):
        if path not in sys.path:
            sys.path.insert(0, path)


def add_import_roots(roots: list[Path]) -> None:
    """Put each project root on `sys.path`, once each, so an inherited model imports from the
    repo that owns it without a `--pythonpath`. A path given explicitly still goes in front."""
    for root in reversed([str(r.resolve()) for r in roots]):
        if root not in sys.path:
            sys.path.insert(0, root)


def _get_module(module_name: str) -> Any:
    """Import a module, reporting an import failure as a model error."""
    try:
        return import_module(module_name)
    except ImportError as exc:
        raise SLDBModelError(f"Failed to import module '{module_name}'.") from exc


def import_module_attr(module_name: str, attr_path: str) -> Any:
    """Follow a dotted attribute path inside an imported module."""
    obj = _get_module(module_name)
    try:
        for attr in attr_path.split("."):
            obj = getattr(obj, attr)
    except AttributeError as exc:
        raise SLDBModelError(f"Attribute '{attr_path}' not found in '{module_name}'.") from exc
    return obj


def translate_legacy(module_name: str) -> str:
    """Traduce un prefijo de modulo legado al modulo vigente."""
    for old_prefix, new_prefix in LEGACY_MODULE_PREFIXES:
        if module_name == old_prefix or module_name.startswith(f"{old_prefix}."):
            return new_prefix + module_name[len(old_prefix):]
    return module_name
