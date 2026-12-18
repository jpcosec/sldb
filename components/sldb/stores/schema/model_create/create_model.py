"""Generate a model from a JSON declaration, check it, write it and register it.

`sldb.api.create_model` turns a `ModelDeclaration` (fields as `[{name, type, description,
required?, default?, enum?}]`) into a `StructuredNLDoc` module under `<pythonpath>/<target_package>/`, refuses a module that does not import and
roundtrip, and registers it.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.schema.model_create.model_declaration import ModelDeclaration
from sldb.stores.schema.model_create.model_generation import generate_model
from sldb.stores.schema.model_registry.add_model import add_model
from sldb.stores.schema.model_registry.generated_package import GENERATED_PACKAGE
from sldb.stores.schema.model_registry.model_registration import ModelRegistration
from sldb.stores.open_store import open_store

DEFAULT_PACKAGE = GENERATED_PACKAGE


def create_model(
    store: str | Path | None,
    declaration: ModelDeclaration | dict[str, Any],
    target_package: str = DEFAULT_PACKAGE,
    pythonpath: str | None = None,
) -> ModelRegistration:
    """Generate, check, write and register the model `declaration` describes.

    Args:
        store: The store to register the model in (path, alias, or None to discover it).
        declaration: A `ModelDeclaration`, or the same as a dict (the JSON payload of a model).
        target_package: Package under `pythonpath` to write the generated module into.
        pythonpath: Directory importing the module from; defaults to the store's project root.

    Returns:
        The new registry record (version 1).

    Raises:
        SLDBModelError: When the declaration is invalid or the generated module fails its check.
    """
    location = open_store(store)
    pythonpath = pythonpath or str(location.project_root)
    model = declaration if isinstance(declaration, ModelDeclaration) else ModelDeclaration.model_validate(declaration)
    _path, ref, _source = generate_model(location.store_path, model, target_package, pythonpath)
    return add_model(location.store_path, ref, pythonpath)
