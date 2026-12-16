"""The store-level parts of a package declaration merged over a store's (`install_package`):
the `include` rules and the tag declarations join by name or identity, and one redeclared
differently conflicts. Also the models a package effectively contributes: its own, plus
`RuleDoc` when it seeds rule documents it tracks, so those rules run from the install
alone, without a separate model registration."""
from __future__ import annotations

import copy
from typing import Any

from sldb.stores.packages.package_declaration import PackageDeclaration
from sldb.stores.packages.package_model import PackageModel
from sldb.stores.store_declaration import StoreDeclaration

RULE_MODEL_REF = "sldb.models.rule_doc:RuleDoc"


def effective_models(declaration: PackageDeclaration) -> list[PackageModel]:
    """The package's models, plus `RuleDoc` when a tracked seed document is one."""
    models = list(declaration.models)
    if _seeds_tracked_rules(declaration) and all(m.name != "RuleDoc" for m in models):
        models.append(PackageModel(ref=RULE_MODEL_REF))
    return models


def _seeds_tracked_rules(declaration: PackageDeclaration) -> bool:
    """Whether a seed the install will track is a `RuleDoc` document."""
    return any(s.tracked and s.document and s.document.get("model") == "RuleDoc" for s in declaration.seeds)


def merge_store_parts(merged: StoreDeclaration, declaration: PackageDeclaration) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """`(added, present)` for `include`, `tag_namespaces` and `tag_models`, merged in place.

    Raises:
        ValueError: a tag namespace is already declared differently in the store.
    """
    include = _merge_include(merged, declaration)
    namespaces = _merge_tag_namespaces(merged, declaration)
    tag_models = _merge_tag_models(merged, declaration)
    added = {"include": include[0], "tag_namespaces": namespaces[0], "tag_models": tag_models[0]}
    present = {"include": include[1], "tag_namespaces": namespaces[1], "tag_models": tag_models[1]}
    return added, present


def _merge_include(merged: StoreDeclaration, declaration: PackageDeclaration) -> tuple[list[str], list[str]]:
    """`(added, present)` include labels; an entry joins unless the store already declares it."""
    present = [_include_label(e) for e in declaration.include if e in merged.include]
    new: list[dict[str, Any]] = []
    for entry in declaration.include:
        if entry not in merged.include and entry not in new:
            new.append(entry)
    merged.include.extend(copy.deepcopy(entry) for entry in new)
    return [_include_label(e) for e in new], present


def _include_label(entry: dict[str, Any]) -> str:
    """`model:glob` (or its paths) — how an include rule is named in the install report."""
    if entry.get("glob"):
        return f"{entry.get('model', '')}:{entry['glob']}"
    paths = ",".join(p if isinstance(p, str) else p.get("path", "") for p in entry.get("paths") or [])
    return f"{entry.get('model', '')}:{paths}"


def _merge_tag_namespaces(merged: StoreDeclaration, declaration: PackageDeclaration) -> tuple[list[str], list[str]]:
    """`(added, present)` namespace names; one declared otherwise in the store is a conflict."""
    by_name = {n.name: n for n in merged.tag_namespaces}
    for namespace in declaration.tag_namespaces:
        if namespace.name in by_name:
            _same_namespace(declaration.name, namespace, by_name[namespace.name])
    present = [n.name for n in declaration.tag_namespaces if n.name in by_name]
    new = [n for n in declaration.tag_namespaces if n.name not in by_name]
    merged.tag_namespaces.extend(n.model_copy(deep=True) for n in new)
    return [n.name for n in new], present


def _same_namespace(package: str, namespace: Any, existing: Any) -> None:
    """Raises ValueError when the store declares `namespace` with another definition."""
    if existing.model_dump(exclude_none=True) != namespace.model_dump(exclude_none=True):
        raise ValueError(f"package {package!r}: tag namespace {namespace.name!r} is already declared differently in the store")


def _merge_tag_models(merged: StoreDeclaration, declaration: PackageDeclaration) -> tuple[list[str], list[str]]:
    """`(added, present)` tag-model names, in declaration order and without repeats."""
    wanted = list(dict.fromkeys(declaration.tag_models))
    present = [m for m in wanted if m in merged.tag_models]
    new = [m for m in wanted if m not in merged.tag_models]
    merged.tag_models.extend(new)
    return new, present
