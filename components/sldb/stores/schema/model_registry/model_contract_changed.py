"""Whether a registered model's contract moved since the store indexed it."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.schema.model_registry.load_registered_model import load_registered_model
from sldb.stores.store_argument import store_path_of
from sldb.store.io import load_models_index, load_store_index
from sldb.store.layout import project_root
from sldb.store.model_node import contract_moved


def model_contract_changed(store: str | Path | Any, model_type: Any) -> bool:
    """Whether `model_type`'s contract differs from the hash the store recorded for it.

    `model_type` is a model class or a registered model name/reference. An unregistered
    model, or one whose stored contract hash is empty, has not moved: False.
    """
    store_path = store_path_of(store)
    entry, model_class = _entry_and_class(store_path, model_type)
    if entry is None:
        return False
    return contract_moved(load_models_index(project_root(store_path) / entry.models_index), model_class)


def _entry_and_class(store_path: Path, model_type: Any) -> tuple[Any, Any]:
    """The store entry naming `model_type` and its class (resolved when only a name was given)."""
    name = model_type if isinstance(model_type, str) else model_type.__name__
    entry = next((m for m in load_store_index(store_path).models if _matches(m, name, model_type)), None)
    if entry is None:
        return None, None
    model_class = load_registered_model(store_path, entry.name).model_type if isinstance(model_type, str) else model_type
    return entry, model_class


def _matches(entry: Any, name: str, model_type: Any) -> bool:
    """Whether a store entry is the model `name` (or the reference `model_type`)."""
    return entry.name == name or entry.model_ref == model_type or entry.model_ref.replace(":", ".") == model_type
