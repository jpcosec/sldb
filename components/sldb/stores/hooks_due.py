"""`sldb.api.hooks_due(store, desde=None, pythonpath=None)`: the hooks the store's write events fire.

Reads `sldb.api.events` from the cursor `desde` and, for each document event, the `__hooks__`
of the document's model (`model_hooks`): a hook fires when the event's action is in its `on` and
its `when` holds on the document's payload as the index holds it now (a deleted document has
no payload: only a hook without `when` fires on `delete`). Each firing is `{hook, subject,
model, name, event, type, run}`, with `run`'s `{subject}`, `{model}` and `{name}` filled.
Nothing runs here and nothing is written: the consumer runs the firings and keeps the cursor.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.store.edge_index.model_hooks import hooks_of
from sldb.store.edge_index.node_ids import doc_node_id
from sldb.store.graph.language.predicate_documents import payload_holds
from sldb.stores.edge_reading import edge_node
from sldb.stores.events import events
from sldb.stores.open_store import open_store
from sldb.stores.schema.model_registry.load_registered_model import load_registered_model


def hooks_due(store: str | Path | None, desde: str | None = None, pythonpath: str | None = None) -> dict[str, Any]:
    """`{firings, cursor}`: the hooks fired by the events after `desde`; see the module."""
    store_path = open_store(store, mode="readonly").store_path
    answer = events(store_path, desde=desde)
    models: dict[str, list] = {}
    firings = [firing for event in answer["events"] for firing in _fired(store_path, pythonpath, event, models)]
    return {"firings": firings, "cursor": answer["cursor"]}


def _fired(store_path: Path, pythonpath: str | None, event: dict[str, Any], models: dict[str, list]) -> list[dict[str, Any]]:
    """The firings of one event: none unless it is a document event of a model with hooks."""
    if not event["type"].startswith("sldb.document.") or event["subject"].count(":") != 1:
        return []
    model, name = event["subject"].split(":", 1)
    hooks = models.setdefault(model, _hooks(store_path, pythonpath, model))
    action = event["type"].rsplit(".", 1)[-1]
    live = [hook for hook in hooks if action in hook.on]
    payload = _payload(store_path, event["subject"]) if any(hook.when for hook in live) else {}
    return [_firing(hook, event, model, name) for hook in live if not hook.when or (payload is not None and payload_holds(hook.when, payload))]


def _hooks(store_path: Path, pythonpath: str | None, model: str) -> list:
    try:
        return hooks_of(load_registered_model(store_path, model, pythonpath).model_type)
    except Exception:
        return []  # a model the store no longer registers has no hooks to fire


def _payload(store_path: Path, export_id: str) -> dict[str, Any] | None:
    node = edge_node(store_path, doc_node_id(export_id), include_linked=False)
    return dict(node.payload or {}) if node is not None else None


def _firing(hook: Any, event: dict[str, Any], model: str, name: str) -> dict[str, Any]:
    run = hook.run.replace("{subject}", event["subject"]).replace("{model}", model).replace("{name}", name)
    return {"hook": hook.name, "subject": event["subject"], "model": model, "name": name, "event": event["id"], "type": event["type"], "run": run}
