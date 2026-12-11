"""Import a model class from its `module:ClassName` reference.

Moved here from `sldb.cli.model_utils` (removed 2026-11-30).
"""

from __future__ import annotations

import sys
from importlib import import_module
from pathlib import Path
from typing import Any

from sldb.store.edge_index.inherited_fields import inherits_of
from sldb.store.edge_index.state_machine import machine_of
from sldb.core.exceptions import SLDBModelError
from sldb.models.structured_doc import StructuredNLDoc
from sldb.store.model_contract import doc_anchor_fields, indexed_fields

LEGACY_MODULE_PREFIXES: tuple[tuple[str, str], ...] = (
    ("spec2viz.sldb_models", "sldb.models.notation_models"),
)


def _setup_sys_path(pythonpath: str | None) -> None:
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


def _import_module_attr(module_name: str, attr_path: str) -> Any:
    """Follow a dotted attribute path inside an imported module."""
    obj = _get_module(module_name)
    try:
        for attr in attr_path.split("."):
            obj = getattr(obj, attr)
    except AttributeError as exc:
        raise SLDBModelError(f"Attribute '{attr_path}' not found in '{module_name}'.") from exc
    return obj


def _translate_legacy(module_name: str) -> str:
    """Traduce un prefijo de modulo legado al modulo vigente."""
    for old_prefix, new_prefix in LEGACY_MODULE_PREFIXES:
        if module_name == old_prefix or module_name.startswith(f"{old_prefix}."):
            return new_prefix + module_name[len(old_prefix):]
    return module_name


def resolve_model_ref(model_ref: str, pythonpath: str | None = None) -> type[StructuredNLDoc]:
    """Import the StructuredNLDoc subclass a model reference names.

    Args:
        model_ref: Reference of the form `module:ClassName` (the attribute may be dotted).
        pythonpath: Directory to import the module from, ahead of the working directory.

    Returns:
        The model class.

    Raises:
        SLDBModelError: When the reference is malformed, cannot be imported, does not
            name a StructuredNLDoc subclass, or its `__indexed__` names a field that does not
            exist or is not a scalar or a list of scalars, or its `__doc_anchors__` (or a field
            with the reserved `__anchor_state` suffix) is declared wrongly (GO07), or its
            `__inherits__` names a field it does not have or a mode that is not `union`/`first`, or
            its `__state_machine__` is declared wrongly (`state_machine.machine_of`).
    """
    if ":" not in model_ref:
        raise SLDBModelError("Model reference must use the form 'module:ClassName'.")
    _setup_sys_path(pythonpath)
    module_name, attr_path = model_ref.split(":", 1)
    obj = _import_module_attr(_translate_legacy(module_name), attr_path)
    if not isinstance(obj, type) or not issubclass(obj, StructuredNLDoc):
        raise SLDBModelError(f"'{model_ref}' is not a StructuredNLDoc subclass.")
    indexed_fields(obj)
    doc_anchor_fields(obj)
    try:
        inherits_of(obj)
        machine_of(obj)
    except ValueError as exc:
        raise SLDBModelError(str(exc)) from exc
    return obj


def same_model_class(ref_a: str, ref_b: str, pythonpath: str | None = None) -> bool:
    """Whether two references name one class: equal strings, or both import to the same object
    (`deskops.models.atom:AtomDoc` is `deskops.models:AtomDoc` when the package re-exports it)."""
    if ref_a == ref_b:
        return True
    try:
        return resolve_model_ref(ref_a, pythonpath) is resolve_model_ref(ref_b, pythonpath)
    except SLDBModelError:
        return False
