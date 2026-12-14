"""Model primitives: `models_declare`, `models_read`, `models_remove`."""

from __future__ import annotations

from typing import Any
import sldb.api as api

from .changes import apply_changes
from .envelope import conflict, missing, rejected, usage


def _declared_name(request: dict[str, Any], verb: str) -> Any:
    name = request.get("class") or request.get("name") or request.get("model")
    if not name:
        raise usage(f"`{verb}` needs `class`")
    return name


def _declare_property(ctx: Any, name: Any, request: dict[str, Any]) -> dict[str, Any]:
    payload = {"title": request.get("title") or name, "name": name, "source_types": request.get("source_types") or request.get("sources") or [], "target_types": request.get("target_types") or request.get("targets") or [], "cardinality": request.get("cardinality") or "many_to_many", "description": request.get("description", "")}
    result = apply_changes(ctx, [{"id": str(name), "action": "create", "model": "RelationTypeDoc", "payload": payload}])
    if result["rejections"]:
        raise rejected("declaring the relation type was rejected", {"rejections": result["rejections"]})
    return {"class": name, "kind": "property", "draft": False}


def _declare_class(ctx: Any, name: Any, request: dict[str, Any]) -> dict[str, Any]:
    fields = request.get("fields") or []
    if not fields:
        raise rejected("a model declaration needs at least one field", {"class": name})
    declaration = {"name": name, "fields": fields, **{k: request[k] for k in ("template", "base", "containment", "references", "compositions", "semantics", "authority", "family") if request.get(k) is not None}}
    created = api.create_model(ctx.store_path, declaration, pythonpath=str(ctx.project_root))
    return {"class": name, "kind": "class", "draft": False, "model_ref": created.model_ref if hasattr(created, "model_ref") else None}


def models_declare(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Declare a model (JSON data compiled to its class) or, with `kind: property`, a relation type."""
    name = request.get("class") or request.get("name")
    if not name:
        raise usage("`models_declare` needs `class` (or `name`)")
    if request.get("kind") == "property":
        return _declare_property(ctx, name, request)
    return _declare_class(ctx, name, request)


def models_read(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """One description of a model: its shape, fields and template anchors."""
    name = _declared_name(request, "models_read")
    if not api.is_model_registered(ctx.store_path, str(name)):
        raise missing(f"the store registers no model named {name!r}", {"class": name})
    description = api.describe_model(ctx.store_path, str(name), pythonpath=str(ctx.project_root)).model_dump(mode="json")
    fields, documents = description.pop("fields", []), description.pop("documents", [])
    model_type = api.load_registered_model(ctx.store_path, str(name), pythonpath=str(ctx.project_root)).model_type
    return {"class": name, "shape": description, "fields": fields, "template_anchors": api.template_anchors(model_type), "documents": documents}


def _live_documents(ctx: Any, name: Any, request: dict[str, Any]) -> list[Any]:
    live = api.select_documents(ctx.store_path, {"model": str(name)})
    if live and not request.get("untrack_documents"):
        raise conflict(f"{len(live)} document(s) of {name} are live; say what happens to them (`untrack_documents: true`)", {"class": name, "documents": len(live)})
    return live


def models_remove(ctx: Any, request: dict[str, Any]) -> dict[str, Any]:
    """Retire a model's declaration; live documents need an explicit `untrack_documents` first."""
    name = _declared_name(request, "models_remove")
    if request.get("confirm") is not True:
        raise conflict("removing a model needs `confirm: true`; nothing was removed", {"class": name})
    live = _live_documents(ctx, name, request)
    untrack = bool(request.get("untrack_documents"))
    api.remove_model(ctx.store_path, str(name), untrack_documents=untrack)
    return {"class": name, "retired": True, "untracked": len(live) if untrack else 0}
