"""Save or update a `ViewDoc` in the store."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.doc_status import doc_exists
from sldb.stores.documents.create_document import create_document
from sldb.stores.documents.payload_save import save_document_payload
from sldb.stores.open_store import open_store
from sldb.stores.schema.model_registry.add_model import add_model
from sldb.stores.schema.model_registry.load_registered_model import load_registered_model
from sldb.views.notations.projection_constants import VIEW_MODEL, VIEWS_DIR
from sldb.views.notations.projection_filters import plan


def _register_model(store_path: Path, pythonpath: str | None) -> None:
    """Make sure the ViewDoc model is registered in the store."""
    try:
        load_registered_model(store_path, VIEW_MODEL, pythonpath)
    except Exception:
        add_model(store_path, "sldb.models.notation_models:ViewDoc", pythonpath)


def _payload(view: dict[str, Any], name: str) -> dict[str, Any]:
    """The view with `id`, `name` and `title` defaulted to its name."""
    payload = dict(view)
    for key in ("id", "name", "title"):
        payload.setdefault(key, name)
    return payload


def _write(store_path: Path, target: Path, name: str, payload: dict[str, Any], pythonpath, actor) -> None:
    """Update the ViewDoc if it exists, create it at `target` otherwise."""
    if doc_exists(store_path, f"{VIEW_MODEL}/{name}"):
        save_document_payload(store_path, VIEW_MODEL, name, payload, pythonpath=pythonpath, actor=actor)
    else:
        create_document(store_path, VIEW_MODEL, target, payload, name=name, pythonpath=pythonpath, actor=actor)


def save_projection_view(
    store: Path | str,
    name: str,
    view: dict[str, Any],
    pythonpath: str | None = None,
    actor: str | None = None,
) -> dict[str, Any]:
    """Save or update a `ViewDoc` in the store."""
    store_path = Path(store)
    clean_name = name.split(":", 1)[-1]
    _register_model(store_path, pythonpath)
    root = Path(open_store(store_path).project_root).resolve()
    plan(view)
    payload = _payload(view, clean_name)
    _write(store_path, root / VIEWS_DIR / f"{clean_name}.md", clean_name, payload, pythonpath, actor)
    return {"ref": f"{VIEW_MODEL}:{clean_name}", "saved": True}
