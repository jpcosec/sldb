"""Class-level attributes and draft status of a registered model, for its description."""

from __future__ import annotations

from pathlib import Path
from typing import Any


_SKIP_ATTRS = {"__doc__", "__annotations__", "__module__", "__qualname__"}


def model_class_attrs(model_type: type) -> dict[str, Any]:
    """Docstring, declared class attributes, and the named contract attributes of a model."""
    return {**_declared_attrs(model_type), **_fixed_attrs(model_type)}


def _declared_attrs(model_type: type) -> dict[str, Any]:
    """Docstring, reference models and every declared dunder attribute (nearest wins)."""
    declared = getattr(model_type, "__reference_models__", {}) or {}
    return {
        "docstring": (getattr(model_type, "__doc__", None) or "").strip(),
        "reference_models": {str(k): [str(v) for v in vs] for k, vs in declared.items()},
        "class_attributes": declared_class_attributes(model_type),
    }


def _fixed_attrs(model_type: type) -> dict[str, Any]:
    """Containment, references, compositions, semantics map, authority, template and placement."""
    return {
        "containment": dict(getattr(model_type, "__containment__", {}) or {}),
        "references": list(getattr(model_type, "__references__", []) or []),
        "compositions": dict(getattr(model_type, "__compositions__", {}) or {}),
        "semantics_map": dict(getattr(model_type, "__semantics__", {}) or {}),
        "authority": str(getattr(model_type, "__authority__", "generated")),
        "template": str(getattr(model_type, "__template__", "")),
        "path_pattern": str(getattr(model_type, "__path_pattern__", "") or ""),
        "cardinality": str(getattr(model_type, "__cardinality__", "many") or "many"),
    }


def declared_class_attributes(model_type: type) -> dict[str, Any]:
    """JSON-plain dunder attributes declared on the class or its bases; the nearest declaration wins."""
    found: dict[str, Any] = {}
    for klass in model_type.__mro__:
        for key, value in vars(klass).items():
            if _is_declared_attr(key, value) and key not in found:
                found[key] = _plain(value)
    return found


def _is_declared_attr(key: str, value: Any) -> bool:
    """A dunder name outside pydantic's own machinery, holding a JSON-plain value."""
    plain_name = key.startswith("__") and key.endswith("__") and key not in _SKIP_ATTRS and not key.startswith("__pydantic")
    return plain_name and _is_plain(value)


def _is_plain(value: Any) -> bool:
    """Whether the value is JSON-plain data: scalar, or dict/list/tuple/set of them."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return True
    if isinstance(value, dict):
        return all(isinstance(k, str) and _is_plain(v) for k, v in value.items())
    return isinstance(value, (list, tuple, set, frozenset)) and all(_is_plain(v) for v in value)


def _plain(value: Any) -> Any:
    """The plain value as JSON data: tuples and sets become lists (sets sorted by repr)."""
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, (set, frozenset)):
        return [_plain(v) for v in sorted(value, key=repr)]
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value


def draft_status(store_path: Path, model_name: str, pythonpath: str | None) -> dict[str, Any]:
    """Whether the model has a draft file, and where; unlocatable sources mean no draft."""
    from sldb.stores.schema.model_drafts.source_location import locate_model_source

    try:
        src = locate_model_source(store_path, model_name, pythonpath)
        if src.draft_path.exists():
            return {"has_draft": True, "draft_path": str(src.draft_path)}
    except Exception:
        pass
    return {"has_draft": False, "draft_path": None}
