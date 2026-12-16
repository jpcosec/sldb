"""The parts of a `ViewDoc` section (GD25): an edges entry, and the normalizers of its other keys."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_serializer

DIRECTIONS = ("out", "in")
TRANSITION_KEYS = ("from_field", "relation")


class ViewEdge(BaseModel):
    """The neighbours of each row along one relation, in one direction, under one row key.

    Without `fields` each neighbour is its id; with `fields` each neighbour is
    `{export_id, version, fields}` with those fields of the neighbour's document."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    relation: str = Field(description="Relation type of the edges followed.")
    direction: str = Field(description="`out` (edges leaving the row) or `in` (edges reaching it).")
    key: str = Field(default="", alias="as", description="Row key the neighbours go under; `<direction>:<relation>` when absent.")
    fields: list[str] = Field(default_factory=list, description="Fields of each neighbour to return (`*` = every projected field); empty = neighbour ids only.")

    @field_validator("relation")
    @classmethod
    def _named(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("an edges entry needs a relation")
        return value

    @field_validator("direction")
    @classmethod
    def _direction(cls, value: str) -> str:
        if value not in DIRECTIONS:
            raise ValueError(f"direction {value!r} must be out or in")
        return value

    @field_validator("fields", mode="before")
    @classmethod
    def _fields(cls, value: Any) -> list[str]:
        return normalize_names(value, "fields")

    @model_serializer(mode="wrap")
    def _as_declared(self, handler) -> dict[str, Any]:
        """The dump names the key `as`, as the document declares it; `fields` only when declared."""
        dumped = handler(self)
        declared = {"relation": dumped["relation"], "direction": dumped["direction"], "as": dumped["key"]}
        return {**declared, "fields": dumped["fields"]} if dumped["fields"] else declared

    def row_key(self) -> str:
        """`as`, else `<direction>:<relation>`."""
        return self.key or f"{self.direction}:{self.relation}"


def normalize_transitions(value: Any) -> dict[str, Any] | None:
    """`{from_field, relation}` (and optionally `from_model`), or None when absent. `relation` is
    one relation type or a list of them; `from_model` qualifies a bare `from_field` value
    (`open` reads as `<from_model>:open`)."""
    if value is None:
        return None
    _check_transitions_shape(value)
    cleaned = _cleaned_transitions(value)
    _require_transition_names(cleaned)
    return _with_from_model(cleaned, value)


def _check_transitions_shape(value: Any) -> None:
    """Que `value` sea el mapping exacto de una transición: `TRANSITION_KEYS` y, a lo sumo, `from_model`."""
    if not isinstance(value, dict) or not set(TRANSITION_KEYS) <= set(value) or set(value) - {*TRANSITION_KEYS, "from_model"}:
        raise ValueError(f"transitions must be a mapping with exactly {list(TRANSITION_KEYS)} and optionally from_model, got {value!r}")


def _cleaned_transitions(value: dict) -> dict[str, Any]:
    """`from_field` y `relation` limpios: strings sin espacios, y `relation` lista salvo que ya viniera como tal."""
    relations = value["relation"] if isinstance(value["relation"], list) else [value["relation"]]
    cleaned: dict[str, Any] = {"from_field": str(value["from_field"] or "").strip(), "relation": [str(r or "").strip() for r in relations]}
    if not isinstance(value["relation"], list):
        cleaned["relation"] = cleaned["relation"][0]
    return cleaned


def _require_transition_names(cleaned: dict[str, Any]) -> None:
    """Que `from_field` y cada `relation` limpia queden no vacíos."""
    if not cleaned["from_field"] or not cleaned["relation"] or not all(cleaned["relation"]):
        raise ValueError("transitions.from_field and transitions.relation cannot be blank")


def _with_from_model(cleaned: dict[str, Any], value: dict) -> dict[str, Any]:
    """El `from_model` limpio sobre la transición, si venía; en blanco es un error."""
    if "from_model" not in value:
        return cleaned
    if not str(value["from_model"] or "").strip():
        raise ValueError("transitions.from_model cannot be blank")
    return {**cleaned, "from_model": str(value["from_model"]).strip()}


def normalize_names(value: Any, what: str) -> list[str]:
    """A list of non-blank strings; None is the empty list."""
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError(f"{what} must be a list of non-blank strings, got {value!r}")
    return list(value)
