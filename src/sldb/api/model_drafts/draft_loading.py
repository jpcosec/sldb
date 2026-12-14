"""Load a model class from a draft source file without replacing the imported module.

Moved here from `sldb.cli.commands.models_utils`.
"""

from __future__ import annotations

import importlib.util
import sys
from importlib.machinery import SourceFileLoader
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from sldb.api.model_registry.model_import import setup_sys_path
from sldb.core.exceptions import SLDBModelDraftError


def _init_chain(parent: Path) -> list[str]:
    """Directory names from `parent` up while each holds an `__init__.py`, outermost first."""
    chain: list[str] = []
    current = parent
    while current.name and (current / "__init__.py").exists():
        chain.append(current.name)
        current = current.parent
    return list(reversed(chain))


def _suffix_candidate(parent_parts: list[str], module_parts: list[str]) -> list[str]:
    """Longest prefix of the registered module matching the file's trailing directories."""
    for length in range(len(module_parts), 0, -1):
        if parent_parts[-length:] == module_parts[:length]:
            return module_parts[:length]
    return []


def _package_for_path(path: Path, module_name: str) -> str:
    """Package a source file belongs to, so its relative imports resolve as if it were
    imported under its real name instead of under the registered ``<module>__draft__``.

    The registered module may be a package that re-exports a class defined in a
    submodule file; deriving ``__package__`` from that name alone would resolve
    ``from .base import ...`` against the package's parent. The file's own location
    (its ``__init__`` chain, or the registered name as a suffix of its directory)
    names the package it actually lives in.
    """
    is_init = path.name.removesuffix(".temp").removesuffix(".py") == "__init__"
    resolved = path.resolve()
    module_parts = module_name.split(".")
    options = (_init_chain(resolved.parent), _suffix_candidate(list(resolved.parent.parts), module_parts))
    candidates = [c for c in options if c]
    if candidates:
        return ".".join(max(candidates, key=len))
    return module_name if is_init else ".".join(module_parts[:-1])


def load_model_from_path(path: Path, module_name: str, attr_path: str, pythonpath: str | None) -> Any:
    """Execute a model source file as a draft submodule of its own package and return the class.

    Raises:
        SLDBModelDraftError: When no loader can be built for the file.
    """
    setup_sys_path(pythonpath)
    package = _package_for_path(path, module_name)
    draft_name = f"{package}.__draft__" if package else "__draft__"
    loader = SourceFileLoader(draft_name, str(path))
    spec = importlib.util.spec_from_loader(draft_name, loader)
    if spec is None or spec.loader is None:
        raise SLDBModelDraftError(f"Could not load model draft from {path}.")
    module = importlib.util.module_from_spec(spec)
    # Register before executing: with `from __future__ import annotations` pydantic
    # resolves deferred annotations through sys.modules[cls.__module__], which a
    # bare module_from_spec never populates ('X is not fully defined' on validate).
    sys.modules[draft_name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(draft_name, None)
        raise
    loaded = extract_attr(module, attr_path)
    _rebuild_deferred(loaded, vars(module))
    return loaded


def _rebuild_deferred(cls: Any, namespace: dict[str, Any]) -> None:
    """``model_rebuild`` the loaded class and its nested submodels, each with its own module
    namespace: a submodel from a sibling module keeps deferred references of its own."""
    seen: set[int] = set()

    def visit(model: Any) -> None:
        if not (isinstance(model, type) and issubclass(model, BaseModel)) or id(model) in seen:
            return
        seen.add(id(model))
        module = sys.modules.get(model.__module__)
        merged = {**namespace, **(vars(module) if module is not None else {})}
        try:
            model.model_rebuild(_types_namespace=merged)
        except Exception:  # noqa: BLE001 - a genuinely broken model fails later, naming itself
            pass
        for field in getattr(model, "model_fields", {}).values():
            for nested in _model_classes(field.annotation):
                visit(nested)

    visit(cls)


def _model_classes(annotation: Any) -> list[type[BaseModel]]:
    found: list[type[BaseModel]] = []
    stack = [annotation]
    while stack:
        item = stack.pop()
        if isinstance(item, type) and issubclass(item, BaseModel):
            found.append(item)
        else:
            stack.extend(getattr(item, "__args__", ()) or ())
    return found


def extract_attr(obj: Any, attr_path: str) -> Any:
    """Follow a dotted attribute path from an object."""
    for attr in attr_path.split("."):
        obj = getattr(obj, attr)
    return obj
