"""The declared list orders of a `ViewDoc` section (GD25): a list the row shows, sorted by a
declared order of its values."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ViewOrder(BaseModel):
    """A list field of the row, sorted: first the values `order` declares, then the others sorted."""

    model_config = ConfigDict(extra="forbid")

    field: str = Field(description="The row field holding the list.")
    order: list[str] = Field(description="The declared order of its values.")

    @field_validator("field")
    @classmethod
    def _named(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("an order needs a field")
        return value.strip()

    @field_validator("order", mode="before")
    @classmethod
    def _values(cls, value: Any) -> list[str]:
        if not isinstance(value, list) or not value:
            raise ValueError(f"order must be a non-empty list of values, got {value!r}")
        return [str(item) for item in value]
