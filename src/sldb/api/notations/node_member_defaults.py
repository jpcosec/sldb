"""Los defaults de visibilidad de los miembros de una clase que la vista de un nodo completa."""

from __future__ import annotations

from typing import Any

from pydantic_core import PydanticUndefined

from sldb.models.notation.diagram_specs.class_diagram.class_attribute import ClassAttribute
from sldb.models.notation.diagram_specs.class_diagram.class_method import ClassMethod

_MEMBER_KEYS = ("visibility", "static", "abstract")


def _member_defaults(model: type) -> dict[str, Any]:
    """Los defaults de `visibility`/`static`/`abstract` tal como los declara el modelo del miembro."""
    return {
        key: field.default
        for key, field in model.model_fields.items()
        if key in _MEMBER_KEYS and field.default is not PydanticUndefined
    }


def with_member_defaults(path: str, value: Any) -> Any:
    """Compartimento de clase (`attributes`/`methods`): cada miembro dict trae los defaults del modelo que le faltan.

    Los miembros ya resueltos como texto quedan tal cual; lo declarado en el spec nunca se pisa."""
    models = {"attributes": ClassAttribute, "methods": ClassMethod}
    model = models.get(path.rsplit(".", 1)[-1])
    if model is None or not isinstance(value, list):
        return value
    defaults = _member_defaults(model)
    return [{**defaults, **item} if isinstance(item, dict) else item for item in value]
