"""Registering the models a store declares (`stores build`): local ones first, then the inherited;
a model whose origin is not linked here, or whose `model_ref` no longer imports, is skipped with
a warning so the store still opens with the rest. A registered local model whose declared
`model_ref` changed is re-pointed to it, with its documents."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from sldb.stores.schema.model_registry.add_model import add_model
from sldb.stores.schema.model_registry.inherit_model import inherit_model
from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.stores.schema.model_registry.reindex_model import reindex_model
from sldb.stores.store_declaration import StoreDeclaration
from sldb.core.exceptions import SLDBModelError
from sldb.store.io import load_store_index
from sldb.store.layout import store_exists
from sldb.store.model_import_root import import_root
from sldb.store.model_origin import linked_store

logger = logging.getLogger(__name__)


def apply_models(store_path: Path, root: Path, declaration: StoreDeclaration, pythonpath: str | None = None) -> list[str]:
    """Register the declared models that are missing: local ones first, then the inherited.

    An inherited model whose origin store is not linked here (its declared link is
    absent on this machine, as `apply_links` already tolerates) is skipped with a
    `build/link-missing` warning naming the model and the alias, and the rest are
    applied: opening the store to repair the link (`stores list`/`stores add`) must
    not die building the index from the declaration. A local model whose declared
    `model_ref` no longer imports (its class was retired) is likewise skipped with a
    `build/model-missing` warning, so the store still opens with the rest and
    `models remove` can drop it from the declaration. Returns only the models applied.
    """
    registered = {m.name: m.model_ref for m in load_store_index(store_path).models}
    missing = sorted((m for m in declaration.models if m["name"] not in registered), key=lambda m: bool(m.get("origin")))
    applied = [model["name"] for model in missing if (_inherit(store_path, model) if model.get("origin") else _add_local(store_path, root, model, pythonpath))]
    moved = [m for m in declaration.models if not m.get("origin") and m["name"] in registered and registered[m["name"]] != m["model_ref"]]
    return applied + [model["name"] for model in moved if _repoint_local(store_path, root, model, pythonpath)]


def _inherit(store_path: Path, model: dict[str, Any]) -> bool:
    """Inherit a model from its origin store; False (and a warning) when that store is not linked
    here or its class no longer imports (an archived store's package)."""
    if linked_store(store_path, model["origin"]) is None:
        logger.warning("build/link-missing: skipping inherited model '%s': no store is linked as '%s' on this machine (see `sldb stores add`)", model["name"], model["origin"])
        return False
    try:
        inherit_model(store_path, f"{model['origin']}:{model['name']}")
    except SLDBModelError as exc:
        logger.warning("build/model-missing: skipping inherited model '%s' from '%s': it does not import (%s)", model["name"], model["origin"], exc)
        return False
    return True


def _add_local(store_path: Path, root: Path, model: dict[str, Any], pythonpath: str | None = None) -> bool:
    """Register a local model; False (and a warning) when its `model_ref` no longer imports."""
    pythonpath = pythonpath or str(import_root(root, model["model_ref"], model.get("path", "")))
    try:
        add_model(store_path, model["model_ref"], pythonpath, canonical=bool(model.get("canonical")))
    except SLDBModelError as exc:
        logger.warning("build/model-missing: skipping model '%s': declared model_ref '%s' cannot be imported (%s); remove it from the declaration or restore the model class", model["name"], model["model_ref"], exc)
        return False
    return True


def _repoint_local(store_path: Path, root: Path, model: dict[str, Any], pythonpath: str | None = None) -> bool:
    """Re-point a registered local model to the `model_ref` its declaration now names, keeping
    its documents; False (and a warning) when that reference does not import."""
    pythonpath = pythonpath or str(import_root(root, model["model_ref"], model.get("path", "")))
    try:
        reindex_model(store_path, model["name"], pythonpath, model_ref=model["model_ref"])
    except SLDBModelError as exc:
        logger.warning("build/model-missing: keeping model '%s' on its registered reference: declared model_ref '%s' cannot be imported (%s)", model["name"], model["model_ref"], exc)
        return False
    return True


def missing_models(store_path: Path, root: Path, declaration: StoreDeclaration, pythonpath: str | None = None) -> list[dict[str, str]]:
    """Declared local models not registered whose `model_ref` cannot be imported, as
    `{name, model_ref}`: an alert, not an error (the `build/model-missing` skip above)."""
    registered = {m.name for m in load_store_index(store_path).models} if store_exists(store_path) else set()
    local = [m for m in declaration.models if not m.get("origin") and m["name"] not in registered]
    return [{"name": m["name"], "model_ref": m["model_ref"]} for m in local if not _imports(root, m, pythonpath)]


def _imports(root: Path, model: dict[str, Any], pythonpath: str | None = None) -> bool:
    """Whether a declared local model's `model_ref` still imports."""
    try:
        resolve_model_ref(model["model_ref"], pythonpath or str(import_root(root, model["model_ref"], model.get("path", ""))))
    except SLDBModelError:
        return False
    return True
