"""Filtering the write-event stream by a declared subscription (`SubscriptionDoc`).

Phase 2 of docs/architecture/write-event-stream.md: `events(..., suscripcion=...)`
takes a `SubscriptionDoc`, a mapping with its fields, or the name of a
`SubscriptionDoc` document declared in the store (`<name>` or
`SubscriptionDoc:<name>`, read from the store index without importing the
model). An event is kept when its model matches `model` (empty: all), its
action is in `event_types` (empty: all; a provenance event carries no action
and counts as `write`) and `where` holds (empty: always). `where` is the
views' grammar evaluated on the event's document: the document's current
payload from the index under the event data, so event fields such as
`action` win. Filtering never moves the cursor: `events` advances it over
every event, kept or not, so polling a subscription repeats nothing.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from sldb.api.stores.resolve_indexed_document import indexed_payloads
from sldb.core.exceptions import SLDBDocumentTargetError
from sldb.models.subscription_doc import SubscriptionDoc
from sldb.store.graph.language.predicate_documents import payload_holds

_FIELDS = ("title", "name", "model", "where", "event_types", "listener")


def _subscription(store_path: Path, suscripcion: Any) -> dict[str, Any]:
    """The subscription `suscripcion` names, as a validated `SubscriptionDoc` payload."""
    if isinstance(suscripcion, str):
        return _normalized(_declared(store_path, suscripcion))
    if hasattr(suscripcion, "model_dump"):
        return _normalized(suscripcion.model_dump())
    if isinstance(suscripcion, Mapping):
        return _normalized(suscripcion)
    raise SLDBDocumentTargetError(f"invalid subscription: {suscripcion!r}")


def _declared(store_path: Path, ref: str) -> dict[str, Any]:
    """The payload of the `SubscriptionDoc` document `ref` names in the store."""
    name = ref.removeprefix("SubscriptionDoc:").removeprefix("SubscriptionDoc/")
    for row in indexed_payloads(store_path, "SubscriptionDoc"):
        if row["name"] == name:
            return dict(row["payload"] or {})
    raise SLDBDocumentTargetError(f"unknown subscription: {ref!r}")


def _normalized(data: Mapping[str, Any]) -> dict[str, Any]:
    """`data` as a `SubscriptionDoc` payload: known fields only, the rest defaulted."""
    picked = {field: data[field] for field in _FIELDS if field in data}
    picked.setdefault("title", "")
    picked.setdefault("name", "")
    return SubscriptionDoc(**picked).model_dump()


def _subscribed(found: list[dict[str, Any]], suscripcion: Any, store_path: Path) -> list[dict[str, Any]]:
    """`found` kept by the subscription `suscripcion`, or all of it when there is none."""
    if suscripcion is None:
        return found
    return _filter(found, _subscription(store_path, suscripcion), store_path)


def _filter(found: list[dict[str, Any]], sub: dict[str, Any], store_path: Path) -> list[dict[str, Any]]:
    """The events of `found` the subscription `sub` takes, in the same order."""
    payloads = _payloads(found, store_path) if sub["where"] else {}
    return [event for event in found if _takes(event, sub, payloads)]


def _takes(event: dict[str, Any], sub: dict[str, Any], payloads: dict[tuple[str, str], dict[str, Any]]) -> bool:
    """Whether one event passes the subscription's model, action and `where`."""
    data = event["data"]
    if sub["model"] and data.get("model") != sub["model"]:
        return False
    if sub["event_types"] and _action(event) not in sub["event_types"]:
        return False
    if sub["where"]:
        held = payloads.get((data.get("model"), data.get("name")), {})
        return payload_holds(sub["where"], {**held, **data})
    return True


def _action(event: dict[str, Any]) -> str:
    """The action an event reports; a provenance event (no action) is a `write`."""
    return event["data"].get("action") or event["type"].removeprefix("sldb.document.")


def _payloads(found: list[dict[str, Any]], store_path: Path) -> dict[tuple[str, str], dict[str, Any]]:
    """Current index payloads of the events' documents, keyed by `(model, name)`."""
    models = {e["data"].get("model") for e in found} - {None}
    return {
        (row["model"], row["name"]): dict(row["payload"] or {})
        for model in models
        for row in indexed_payloads(store_path, model)
    }
