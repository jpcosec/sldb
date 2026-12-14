"""Resolving a document's model across repos: the caller's path, then the store's own root.

A resolver may decline by returning `None` (so a linked store's `model_ref` resolves
relative to its own repo) or raise; either way the next candidate is tried, and the
caller hears the reason (`clashing_module` when another store's same-named package is
what is already loaded in `sys.modules`).
"""

from __future__ import annotations

import sys
from pathlib import Path

from sldb.store.exceptions import SLDBModelError


def resolve_model_type(resolver, model_ref: str, p_path, store_root: Path, errors: list | None = None):
    """Resolve a model from the caller path, then the store's project root (linked stores'
    model_refs resolve relative to their own repo). Append each exception to `errors` when
    given and return None if neither works, so one bad model neither aborts nor vanishes."""
    for candidate in (p_path, str(store_root)):
        try:
            resolved = resolver(model_ref, candidate)
        except Exception as exc:  # noqa: BLE001 - graceful degradation across repos
            if errors is not None: errors.append(clashing_module(model_ref, candidate) or exc)
            continue
        if resolved is not None:  # a resolver may decline by returning None (model_type_of does)
            return resolved
    return None


def clashing_module(model_ref: str, candidate) -> SLDBModelError | None:
    """`module <m> already imported from <file>` when the module (or its nearest loaded parent)
    already in `sys.modules` comes from a different file than the one under `candidate` would
    load: a second store's same-named package is shadowed by the first import. Detection only;
    the import strategy is unchanged. No module file under `candidate` means no clash to name."""
    if not candidate or ":" not in model_ref:
        return None
    parts = model_ref.split(":", 1)[0].split(".")
    for i in range(len(parts), 0, -1):
        name = ".".join(parts[:i])
        loaded = sys.modules.get(name)
        if loaded is None:
            continue
        return _clash_with(name, loaded, candidate)
    return None


def _clash_with(name: str, loaded, candidate) -> SLDBModelError | None:
    """The clash `name` names under `candidate`, or None when the loaded module is the right one."""
    file = getattr(loaded, "__file__", None)
    expected = expected_module_file(candidate, name) if file else None
    if file and expected is not None and Path(file).resolve() != expected:
        return SLDBModelError(f"module {name} already imported from {Path(file).resolve()}")
    return None  # the nearest loaded module is the right one; no clash behind it


def expected_module_file(candidate, module_name: str) -> Path | None:
    """Where `module_name` would load from under `candidate` (repo root or its `src/`), if there."""
    parts = module_name.split(".")
    for base in (Path(candidate), Path(candidate) / "src"):
        module_file = base.joinpath(*parts[:-1], f"{parts[-1]}.py")
        if module_file.is_file():
            return module_file.resolve()
        package_file = base.joinpath(*parts, "__init__.py")
        if package_file.is_file():
            return package_file.resolve()
    return None
