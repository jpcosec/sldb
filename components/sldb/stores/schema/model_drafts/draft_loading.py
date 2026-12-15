"""Load a model class from a draft source file without replacing the imported module.

Moved here from `sldb.cli.commands.models_utils`.
"""

from __future__ import annotations

import importlib.util
from importlib.machinery import SourceFileLoader
from pathlib import Path
from types import ModuleType
from typing import Any

from pydantic import BaseModel, PydanticUndefinedAnnotation

from sldb.stores.schema.model_registry.model_import import setup_sys_path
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
    if spec is None or spec.loader is None: raise SLDBModelDraftError(f"Could not load model draft from {path}.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _rebuild_defined_models(module)
    return extract_attr(module, attr_path)


def _defined_models(module: ModuleType) -> list[type[BaseModel]]:
    """The pydantic models the executed file itself defines (not the ones it merely imports)."""
    seen: dict[int, type[BaseModel]] = {}
    for value in vars(module).values():
        if isinstance(value, type) and issubclass(value, BaseModel) and value.__module__ == module.__name__: seen[id(value)] = value
    return list(seen.values())


def _rebuild_defined_models(module: ModuleType) -> None:
    """Resolve deferred annotations (``from __future__ import annotations``) against the module namespace.

    This file executes under a draft module name that is never registered in ``sys.modules``, so
    pydantic cannot find the names the annotations cite (``Literal``, nested submodels) and leaves
    the models not fully defined; rebuilding with the executed module's namespace defines them.
    A name that is genuinely undefined keeps the model as pydantic left it, so the caller still
    reports it instead of this loader masking it.
    """
    for model in _defined_models(module):
        try: model.model_rebuild(_types_namespace=vars(module))
        except PydanticUndefinedAnnotation: pass


def extract_attr(obj: Any, attr_path: str) -> Any:
    """Follow a dotted attribute path from an object."""
    for attr in attr_path.split("."):
        obj = getattr(obj, attr)
    return obj
