"""The models a package declares as data (`PackageDeclaration.declared_models`): each one is a
`ModelDeclaration` (fields, template, `base`), generated into the store's project as
`create_model` does and registered by its `module:Class` like any other package model. A
`base` names a model the store registers by then, the package's own included, so a desk can
add a task type that extends `TaskDoc` without writing Python."""

from __future__ import annotations

from pathlib import Path

from sldb.stores.packages.package_declaration import PackageDeclaration
from sldb.stores.packages.package_model import PackageModel
from sldb.stores.schema.model_create.create_model import DEFAULT_PACKAGE
from sldb.stores.schema.model_create.model_generation import generate_model


def generate_declared_models(store_path: Path, root: Path, declaration: PackageDeclaration) -> list[PackageModel]:
    """Generate each declared model's module under the project root; their package models. A
    `base` the package itself registers is read from its reference, before the store has it."""
    own = {m.name: m.ref for m in declaration.models}
    return [
        PackageModel(ref=generate_model(store_path, model.model_copy(update={"base": own.get(model.base or "", model.base)}), DEFAULT_PACKAGE, str(root))[1])
        for model in declaration.declared_models
    ]
