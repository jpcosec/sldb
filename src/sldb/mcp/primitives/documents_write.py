"""Write documents: `documents_write`, `documents_patch`, `documents_untrack`, `documents_delete`."""

from __future__ import annotations

import copy
from typing import Any
import sldb.api as api

from .changes import apply_changes
from .documents_read import doc_exists, doc_version, guard_fields, read_payload
from .envelope import conflict, doc_ref, export_id, missing, rejected, require, slash, usage


def documents_write(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Write a document's whole payload (creating it when the store does not track it yet)."""
    doc = doc_ref(request)
    require(request, "payload")
    action = "update" if doc_exists(ctx, doc) else "create"
    change = {"id": doc[1], "action": action, "model": doc[0], "payload": request["payload"], **guard_fields(request)}
    if action == "create" and request.get("path"):
        change["path"] = request["path"]
    result = apply_changes(ctx, [change])
    if result["rejections"]:
        raise rejected("the write was rejected", {"rejections": result["rejections"]})
    return {"doc": export_id(doc), "version": doc_version(ctx, doc), "batch": result["batch"], "alerts": result["alerts"]}


def _apply_set(doc: tuple[str, str], payload: dict[str, Any], request: dict[str, Any]) -> list[str]:
    changed: list[str] = []
    for path, value in (request.get("set") or {}).items():
        try:
            api.deep_set(payload, path, value, create=True)
        except Exception as error:
            raise rejected(f"cannot set {path!r} on {export_id(doc)}: {error}", {"doc": export_id(doc), "path": path}) from error
        changed.append(path)
    return changed


def _apply_remove(doc: tuple[str, str], payload: dict[str, Any], request: dict[str, Any]) -> list[str]:
    changed: list[str] = []
    for path in request.get("remove") or []:
        try:
            api.deep_delete(payload, path)
        except Exception as error:
            raise rejected(f"cannot remove {path!r} from {export_id(doc)}: {error}", {"doc": export_id(doc), "path": path}) from error
        changed.append(path)
    return changed


def documents_patch(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Set and remove dotted field paths of a tracked document, keeping the rest of its payload."""
    doc = doc_ref(request)
    payload = copy.deepcopy(read_payload(ctx, doc))
    changed = _apply_set(doc, payload, request) + _apply_remove(doc, payload, request)
    if not changed:
        raise usage("`documents_patch` needs a non-empty `set` or `remove`")
    result = apply_changes(ctx, [{"id": doc[1], "action": "update", "model": doc[0], "payload": payload, **guard_fields(request)}])
    if result["rejections"]:
        raise rejected("the patch was rejected", {"rejections": result["rejections"]})
    return {"doc": export_id(doc), "version": doc_version(ctx, doc), "changed": changed, "batch": result["batch"]}


def documents_untrack(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Detach a document from the store; its file stays where it is."""
    doc = doc_ref(request)
    if not doc_exists(ctx, doc):
        raise missing(f"the store tracks no document named {export_id(doc)!r}", {"doc": export_id(doc)})
    ref = api.untrack_document(ctx.store_path, slash(doc), actor=ctx.actor)
    return {"doc": export_id(doc), "detached": True, "path": str(ref.path), "alerts": [a.as_dict() if hasattr(a, "as_dict") else a for a in ref.alerts]}


def documents_delete(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Retire a document; without `confirm` nothing happens, and the file is removed only with `remove_file`."""
    doc = doc_ref(request)
    if request.get("confirm") is not True:
        raise conflict("deleting needs `confirm: true`; nothing was deleted", {"doc": export_id(doc)})
    if not doc_exists(ctx, doc):
        raise missing(f"the store tracks no document named {export_id(doc)!r}", {"doc": export_id(doc)})
    if request.get("remove_file"):
        ref = api.delete_document(ctx.store_path, slash(doc), actor=ctx.actor)
        return {"doc": export_id(doc), "retired": True, "file_removed": True, "path": str(ref.path)}
    ref = api.untrack_document(ctx.store_path, slash(doc), actor=ctx.actor)
    return {"doc": export_id(doc), "retired": True, "detached": True, "file_removed": False, "path": str(ref.path)}
