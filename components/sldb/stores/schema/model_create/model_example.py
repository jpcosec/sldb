"""The example payload a generated model is checked with (`model_check`): one value per field,
from its annotation. A field the model refuses that value for, and that has a default, takes
its default: an inherited field whose base validates it (a closed vocabulary, a pointer
format) is not the new model's to exercise, and a made-up value would fail the check. A
refusal of the model as a whole (a model validator across fields) gives the minimal instance:
required fields with their example, every optional one at its default."""

from __future__ import annotations

import types
import typing
from typing import Any

from pydantic import BaseModel, ValidationError

EXAMPLES: dict[Any, Any] = {str: "example", int: 1, float: 1.5, bool: True}


def example_payload(cls: type[BaseModel]) -> dict[str, Any]:
    """One value per field, from its annotation; a refused optional field takes its default."""
    payload = {name: example(info.annotation) for name, info in cls.model_fields.items()}
    for _ in range(3):  # a model validator runs only once the fields pass: refusals come in rounds
        fallback = _defaults_for(cls, _refused(cls, payload))
        if all(payload[name] == value for name, value in fallback.items()):
            return payload
        payload = {**payload, **fallback}
    return payload


def _defaults_for(cls: type[BaseModel], refused: set[str]) -> dict[str, Any]:
    """The default of each refused field that has one."""
    fields = cls.model_fields
    return {name: fields[name].get_default(call_default_factory=True) for name in refused if not fields[name].is_required()}


def _refused(cls: type[BaseModel], payload: dict[str, Any]) -> set[str]:
    """The top-level fields `cls` refuses in `payload`; every field when the model itself refuses
    it (a model validator, no field named), so the check falls back to the minimal instance."""
    try:
        cls.model_validate(payload)
    except ValidationError as exc:
        locs = [error["loc"] for error in exc.errors()]
        return set(cls.model_fields) if any(not loc for loc in locs) else {str(loc[0]) for loc in locs}
    return set()


def example(annotation: Any) -> Any:
    origin = typing.get_origin(annotation)
    if origin in (typing.Union, types.UnionType):  # `X | None`: an example of X
        return example(next(a for a in typing.get_args(annotation) if a is not type(None)))
    if origin is typing.Literal:
        return typing.get_args(annotation)[0]
    if origin is list:
        return ["example"]
    return EXAMPLES.get(annotation, "example")
