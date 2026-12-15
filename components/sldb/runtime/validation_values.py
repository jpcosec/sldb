"""Los valores extraídos que la validación ajusta antes de juzgarlos contra el modelo."""

from __future__ import annotations

from typing import Any, get_args

from sldb.models.structured_doc import StructuredNLDoc


def is_null_literal(value: Any, field: Any) -> bool:
    """The `null` a None `rev` renders as, read back as None when the field accepts None."""
    return isinstance(value, str) and value.strip() == "null" and field is not None and type(None) in get_args(field.annotation)


def without_absent_defaults(model_type: type[StructuredNLDoc], values: dict[str, Any]) -> dict[str, Any]:
    """A field the document does not carry comes out of extraction as None; if the model gives
    it a default, drop it so the default applies (a field added later does not invalidate the
    documents written before it)."""
    fields = model_type.model_fields
    values = {k: (None if is_null_literal(v, fields.get(k)) else v) for k, v in values.items()}
    return {k: v for k, v in values.items() if not (v is None and k in fields and not fields[k].is_required())}
