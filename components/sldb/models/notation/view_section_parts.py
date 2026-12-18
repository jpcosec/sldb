"""The parts of a `ViewDoc` section (GD25): an edges entry, and the normalizers of its other keys."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_serializer

DIRECTIONS = ("out", "in")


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


def normalize_names(value: Any, what: str) -> list[str]:
    """A list of non-blank strings; None is the empty list."""
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError(f"{what} must be a list of non-blank strings, got {value!r}")
    return list(value)
