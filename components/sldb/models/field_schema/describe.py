"""Describe one field of a model class for forms, schemas and the edge index's field nodes.

Pure pydantic: it lives with the models so the store (which emits a node per field) and the
operations layer can both use it. It was in `sldb.stores.schema`, and the store imported it late
to dodge the cycle (pending R4 in contracts/layers.toml).
"""

from __future__ import annotations

import copy
from enum import Enum
from typing import Any

from pydantic.fields import FieldInfo
from pydantic_core import PydanticUndefined

from sldb.models.field_schema.description import FieldDescription
from sldb.models.field_schema.descriptor import field_descriptor


def describe_field(name: str, field: FieldInfo) -> FieldDescription:
    """Describe one pydantic field: kind, requiredness, enum values, annotation, description, default and pattern.

    Args:
        name: Field name.
        field: The field's `FieldInfo`, e.g. `Model.model_fields[name]`.

    Returns:
        The field description.
    """
    annotation = getattr(field.annotation, "__name__", repr(field.annotation))
    return FieldDescription(**field_descriptor(name, field), annotation=annotation, default=field_default(field), pattern=field_pattern(field))


def field_default(field: FieldInfo) -> Any:
    """The declared default of a field: its `default`, or a fresh `default_factory()` call.

    `None` when the field is required, when a factory cannot be called without arguments,
    or when the declared default itself is `None` (`required` on the description tells
    those apart). Enum defaults are reported as their value.
    """
    if field.is_required():
        return None
    value = _declared_default(field)
    return None if value is PydanticUndefined else _plain_default(value)


def _plain_default(value: Any) -> Any:
    """A declared default as a plain value: enum members unwrapped, the rest copied."""
    if isinstance(value, Enum):
        value = value.value
    try:
        return copy.deepcopy(value)
    except Exception:  # noqa: BLE001 - an uncopyable default is reported as declared
        return value


def _declared_default(field: FieldInfo) -> Any:
    """The field's `default`, a fresh `default_factory()` call, or `PydanticUndefined`."""
    if field.default is not PydanticUndefined:
        return field.default
    if field.default_factory is None:
        return PydanticUndefined
    try:
        return field.default_factory()  # type: ignore[operator]
    except Exception:  # noqa: BLE001 - a factory that needs data has no readable default
        return PydanticUndefined


def field_pattern(field: FieldInfo) -> str | None:
    """The regex pattern a field declares (`Field(pattern=...)`), if any."""
    own = getattr(field, "pattern", None)
    if own is not None:
        return own.pattern if hasattr(own, "pattern") else str(own)
    for meta in getattr(field, "metadata", None) or []:
        pattern = getattr(meta, "pattern", None)
        if pattern is not None:
            return pattern if isinstance(pattern, str) else pattern.pattern  # type: ignore[attr-defined]
    return None
