"""The models a package declares as data (`PackageDeclaration.declared_models`): each one is a
`ModelDeclaration` (fields, template, `base`), generated into the store's project as
`create_model` does and registered by its `module:Class` like any other package model. A
`base` names a model the store registers by then, the package's own included, so a desk can
add a task type that extends `TaskDoc` without writing Python. A store that registers a declared
model under a class of the package itself (the package turned that class into data) is
re-pointed to the generated one; its documents are not touched."""

from __future__ import annotations

from pathlib import Path

from sldb.stores.packages.package_declaration import PackageDeclaration
from sldb.stores.packages.package_model import PackageModel
from sldb.stores.schema.model_create.create_model import DEFAULT_PACKAGE
from sldb.stores.schema.model_create.model_generation import generate_model


def generate_declared_models(store_path: Path, root: Path, declaration: PackageDeclaration) -> list[PackageModel]:
    """Generate each declared model's module under the project root; their package models. A
    `base` the package itself registers, or declares (generated first), is read from its reference."""
    own = {m.name: m.ref for m in declaration.models}
    generated: list[PackageModel] = []
    for model in _base_first(declaration.declared_models):
        ref = generate_model(store_path, model.model_copy(update={"base": own.get(model.base or "", model.base)}), DEFAULT_PACKAGE, str(root))[1]
        own[model.name] = ref
        generated.append(PackageModel(ref=ref))
    return generated


def _base_first(models: list) -> list:
    """The declared models, each after the declared model it extends (a cycle keeps its order)."""
    ordered, pending = [], list(models)
    while pending:
        waiting = {m.name for m in pending}
        ready = [m for m in pending if m.base not in waiting] or pending[:1]
        ordered += ready
        pending = [m for m in pending if all(m is not r for r in ready)]
    return ordered


def repointed(declaration: PackageDeclaration, current) -> list[str]:
    """The declared models `current` registers under a reference into the package's own modules."""
    modules = {declaration.name} | {_module(m.ref) for m in declaration.models}
    refs = {m.get("name"): str(m.get("model_ref") or "") for m in current.models}
    return [m.name for m in declaration.declared_models if m.name in refs and _module(refs[m.name]) in modules - {DEFAULT_PACKAGE}]


def without_models(declaration, names: list[str]):
    """`declaration` (a store's) without the models named `names`."""
    return declaration.model_copy(update={"models": [m for m in declaration.models if m.get("name") not in names]})


def _module(ref: str) -> str:
    return ref.split(":", 1)[0].split(".", 1)[0]
