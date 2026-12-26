"""El mapeo de anotaciones de Pydantic a tipos `xsd/*` y a elecciones cerradas de Kimun."""

from __future__ import annotations

from enum import Enum
from types import UnionType
from typing import Annotated, Any, Literal, Union, get_args, get_origin


def _bare(annotation: Any) -> Any:
    """`T` de `Annotated[T, …]`; cualquier otra anotación, tal cual."""
    return get_args(annotation)[0] if get_origin(annotation) is Annotated else annotation


def unwrap_optional(annotation: Any) -> tuple[Any, bool]:
    """Unwrap `Optional[T]` / `T | None` / `Annotated[T, …]` into `(inner, nullable?)`."""
    annotation = _bare(annotation)
    if get_origin(annotation) in (Union, UnionType):
        args = [a for a in get_args(annotation) if a is not type(None)]
        nullable = len(args) < len(get_args(annotation))
        if len(args) == 1:
            return _bare(args[0]), nullable
        return annotation, nullable
    return annotation, False


def _collection_datatype(inner: Any) -> str | None:
    """El `xsd/*` del elemento de una colección, o el de string si la colección no declara elemento."""
    elem_args = get_args(inner)
    return xsd_datatype(elem_args[0]) if elem_args else "xsd/string"


_SCALARS = {bool: "xsd/boolean", int: "xsd/integer", float: "xsd/double", str: "xsd/string"}


def _scalar_datatype(inner: Any) -> str | None:
    """El `xsd/*` de un escalar, o None si la anotación no mapea a ningún datatype."""
    if get_origin(inner) is Literal:  # `sh/in` lista las opciones como texto
        return "xsd/string" if all(isinstance(value, str) for value in get_args(inner)) else None
    if isinstance(inner, type) and inner in _SCALARS:
        return _SCALARS[inner]
    return "xsd/string" if isinstance(inner, type) and issubclass(inner, Enum) else None


def xsd_datatype(annotation: Any) -> str | None:
    """Map scalar/collection Pydantic field annotations to Kimun `xsd/*` datatypes."""
    inner, _ = unwrap_optional(annotation)
    return _collection_datatype(inner) if get_origin(inner) in (list, set, tuple) else _scalar_datatype(inner)


def enum_choices(annotation: Any) -> list[str] | None:
    """Extract sorted string literals if `annotation` constrains closed `Literal` / `Enum` values."""
    inner, _ = unwrap_optional(annotation)
    origin = get_origin(inner)
    if origin is Literal:
        vals = [str(a) for a in get_args(inner)]
        return sorted(dict.fromkeys(vals))
    if isinstance(inner, type) and issubclass(inner, Enum):
        return sorted(str(e.value) for e in inner)
    return None
