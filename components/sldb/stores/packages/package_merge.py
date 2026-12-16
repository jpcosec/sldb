"""A package's declaration merged over a store's (`install_package`), before anything is written:
models (with `RuleDoc` when rules are seeded) and predicates are added or found present, and one
declared differently is a conflict; includes, tag declarations and folders are added; a seed is
added, or updated when its declaration changed."""

from __future__ import annotations

from typing import Any

from sldb.stores.packages.package_declaration import PackageDeclaration
from sldb.stores.packages.package_merge_store import effective_models, merge_store_parts
from sldb.stores.store_declaration import StoreDeclaration


def merge_package(current: StoreDeclaration, declaration: PackageDeclaration) -> tuple[StoreDeclaration, dict[str, list[str]], dict[str, list[str]], list[str]]:
    """`(merged, added, present, seeds_updated)`: `declaration` over `current`.

    Raises:
        ValueError: a model or predicate of the package is already declared differently.
    """
    merged = current.model_copy(deep=True)
    models = _merge_models(merged, declaration.name, effective_models(declaration))
    predicates = _merge_predicates(merged, declaration)
    store_parts = merge_store_parts(merged, declaration)
    merged.folders.extend(f for f in declaration.folders if f not in merged.folders)
    added = {"models": models[0], "predicates": predicates[0], **store_parts[0]}
    present = {"models": models[1], "predicates": predicates[1], **store_parts[1]}
    return merged, added, present, _merge_seeds(merged, declaration)


def _merge_models(merged: StoreDeclaration, package: str, models: list) -> tuple[list[str], list[str]]:
    """`(added, present)` model names; a model declared under another `model_ref` is a conflict."""
    by_name = {m.get("name"): m for m in merged.models}
    for model in models:
        if model.name in by_name:
            _same_model(package, model, by_name[model.name])
    new = [model for model in models if model.name not in by_name]
    merged.models.extend(_model_entry(model) for model in new)
    return [model.name for model in new], [model.name for model in models if model.name in by_name]


def _model_entry(model: Any) -> dict[str, Any]:
    """The store declaration's entry for a package model."""
    return {"name": model.name, "model_ref": model.ref, **({"canonical": True} if model.canonical else {})}


def _same_model(package: str, model: Any, existing: dict[str, Any]) -> None:
    """Raises ValueError when the store declares `model` under another reference."""
    if existing.get("model_ref") != model.ref:
        raise ValueError(
            f"package {package!r}: model {model.name!r} is already declared with model_ref "
            f"{existing.get('model_ref')!r}, not {model.ref!r}; remove it first (`sldb models remove {model.name}`)"
        )


def _merge_predicates(merged: StoreDeclaration, declaration: PackageDeclaration) -> tuple[list[str], list[str]]:
    """`(added, present)` predicate names; one declared with another axis or description is a conflict."""
    existing = merged.predicates
    for name, spec in declaration.predicates.items():
        if name in existing and (existing[name].get("axis") != spec.get("axis") or existing[name].get("description", "") != spec.get("description", "")):
            raise ValueError(f"package {declaration.name!r}: predicate {name!r} is already declared differently in the store")
    present = [name for name in declaration.predicates if name in existing]
    new = {name: dict(spec) for name, spec in declaration.predicates.items() if name not in existing}
    merged.predicates.update(new)
    return list(new), present


def _merge_seeds(merged: StoreDeclaration, declaration: PackageDeclaration) -> list[str]:
    """Add the seeds the store lacks and replace the ones declared otherwise; the replaced paths."""
    updated: list[str] = []
    by_path = {seed.path: seed for seed in merged.seeds}
    for seed in declaration.seeds:
        existing = by_path.get(seed.path)
        if existing is None:
            merged.seeds.append(seed.model_copy(deep=True))
        elif existing.model_dump(exclude_none=True) != seed.model_dump(exclude_none=True):
            merged.seeds[merged.seeds.index(existing)] = seed.model_copy(deep=True)
            updated.append(seed.path)
    return updated
