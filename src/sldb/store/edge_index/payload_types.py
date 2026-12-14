"""What the payload projection keeps: any JSON-plain value of the extracted payload.

Values are read as the extracted payload holds them (JSON mode), so a date or an enum already
arrives as a string, and a nested model or a dict already arrives as a dict: scalars, lists
(including lists of objects) and dicts all project. Annotations are read for `__indexed__` and
for the fields a payload filter may name: a type whose JSON form can be a plain value (a
scalar, a dict, a model, a list of any of those) counts as projectable.
"""

from __future__ import annotations

import datetime
import enum
import types
import typing
import uuid
from typing import Any

_SCALAR_TYPES = (str, int, float, bool, type(None), enum.Enum, datetime.date, datetime.time, uuid.UUID)
_UNIONS = (typing.Union, types.UnionType)
_SEQUENCES = (list, tuple, set, frozenset)


def is_scalar(value: Any) -> bool:
    """A JSON scalar: str, int, float, bool or None."""
    return value is None or isinstance(value, (str, int, float, bool))


def is_projectable(value: Any) -> bool:
    """A JSON-plain value: a scalar, a dict of them, or a list (possibly empty) of them."""
    if is_scalar(value):
        return True
    if isinstance(value, dict):
        return all(isinstance(k, str) and is_projectable(v) for k, v in value.items())
    return isinstance(value, list) and all(is_projectable(v) for v in value)


def projectable_annotation(tp: Any) -> bool:
    """Whether a field declared with this annotation can hold a JSON-plain value (any payload)."""
    tp = _bare(tp)
    if typing.get_origin(tp) in _UNIONS:
        return all(projectable_annotation(a) for a in typing.get_args(tp))
    if typing.get_origin(tp) in _SEQUENCES:
        return True
    if tp is dict or typing.get_origin(tp) is dict or isinstance(tp, type) and hasattr(tp, "model_fields"):
        return True
    return scalar_annotation(tp) or opaque_annotation(tp)


def scalar_annotation(tp: Any) -> bool:
    """Whether the annotation's JSON form is a scalar."""
    tp = _bare(tp)
    origin = typing.get_origin(tp)
    if origin is typing.Literal:
        return all(is_scalar(a) or isinstance(a, enum.Enum) for a in typing.get_args(tp))
    if origin in _UNIONS:
        return all(scalar_annotation(a) for a in typing.get_args(tp))
    return isinstance(tp, type) and issubclass(tp, _SCALAR_TYPES)


def opaque_annotation(tp: Any) -> bool:
    """`Any` (or a bare `object`): what it holds is only known per value."""
    return _bare(tp) in (Any, object)


def _bare(tp: Any) -> Any:
    """The annotation without `Annotated[...]` metadata."""
    while typing.get_origin(tp) is typing.Annotated:
        tp = typing.get_args(tp)[0]
    return tp
