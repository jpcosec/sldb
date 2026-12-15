"""Translate requested changes (batch or typed forms) into the batch changes `apply_batch` takes.

Shared by the MCP primitives and `sldb serve`: one translation, so a change
meant the same way over HTTP applies exactly as it would over MCP. A malformed
request raises `ChangeUsageError`; each transport maps it to its own refusal.
"""

from __future__ import annotations

import copy
import re
from typing import Any

from sldb.stores.documents.document_payload import runtime_document
from sldb.stores.documents.payload_path_writing import deep_set


class ChangeUsageError(ValueError):
    """A malformed change request: carries the message, never a transport envelope."""


def _slug(*parts: Any) -> str:
    text = "-".join(str(p) for p in parts if p)
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", text).strip("-") or "change"


def _extra(change: dict[str, Any], keys: tuple[str, ...]) -> dict[str, Any]:
    return {k: change[k] for k in keys if change.get(k) is not None}


def _edge_change(change: dict[str, Any]) -> dict[str, Any]:
    """An asserted edge as the `RelationDoc` create `apply_batch` takes."""
    source = change.get("source") or change.get("a")
    target = change.get("target") or change.get("b")
    relation = change.get("relation_type") or change.get("relation") or change.get("r")
    if not (source and target and relation):
        raise ChangeUsageError("an edge fact needs `r`/`relation_type`, `a`/`source` and `b`/`target`")
    name = change.get("name") or _slug(source, relation, target)
    payload = {"title": change.get("title") or f"{source} {relation} {target}", "source_id": source, "target_id": target, "relation_type": relation, "condition": change.get("condition", ""), "attributes": change.get("attributes") or {}, "notes": change.get("notes", "")}
    return {"id": name, "action": "create", "model": "RelationDoc", "payload": payload, **({"path": change["path"]} if change.get("path") else {})}


def _create_change(_store_path: Any, change: dict[str, Any]) -> dict[str, Any]:
    return {"id": change.get("name") or change.get("id"), "action": "create", "model": change.get("model"), "payload": change.get("payload"), **_extra(change, ("path", "expected_version", "expected_source_hash"))}


def _update_change(store_path: Any, change: dict[str, Any]) -> dict[str, Any]:
    name, model = change.get("name") or change.get("id"), change.get("model")
    row: dict[str, Any] = {"id": name, "action": "update", "model": model}
    if change.get("payload") is not None:
        row["payload"] = change["payload"]
    elif change.get("fields"):
        payload = copy.deepcopy(runtime_document(store_path, None, f"{model}/{name}").payload)
        for path, value in change["fields"].items():
            deep_set(payload, path, value, create=True)
        row["payload"] = payload
    return {**row, **_extra(change, ("expected_version", "expected_source_hash"))}


def _delete_change(_store_path: Any, change: dict[str, Any]) -> dict[str, Any]:
    return {"id": change.get("name") or change.get("id"), "action": "delete", "model": change.get("model"), **_extra(change, ("expected_version", "expected_source_hash"))}


_BY_ACTION = {"create": _create_change, "delete": _delete_change, "update": _update_change}


def _special_change(change: dict[str, Any]) -> dict[str, Any] | None:
    action = change.get("action")
    if action in (None, "assert_edge") and (change.get("r") or change.get("relation_type")):
        return _edge_change(change)
    if action == "retract_edge":
        return {"id": change.get("name") or change.get("id"), "action": "delete", "model": "RelationDoc"}
    return None


def _typed_change(store_path: Any, change: dict[str, Any]) -> dict[str, Any]:
    """One typed change (the classic write forms) as a batch change."""
    action = change.get("action")
    special = _special_change(change)
    if special is not None:
        return special
    handler = _BY_ACTION.get(action)
    if handler is not None:
        return handler(store_path, change)
    if change.get("id") and action in ("create", "update", "delete"):
        return change
    raise ChangeUsageError(f"a change carries an action (`create|update|delete|assert_edge|retract_edge`), not {change!r}")


def translate(store_path: Any, changes: Any) -> list[dict[str, Any]]:
    """Every requested change as a batch change `apply_batch` takes."""
    if not isinstance(changes, list) or not changes:
        raise ChangeUsageError("`changes` is a non-empty list of changes")
    translated = [_typed_change(store_path, dict(c)) for c in changes]
    for change in translated:
        if not change.get("id") or change.get("action") not in ("create", "update", "delete"):
            raise ChangeUsageError(f"a batch change needs `id` and an action, not {change!r}")
    return translated
