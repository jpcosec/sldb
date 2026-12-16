"""The computed fields and declared list orders of a `ViewDoc` section (GD25).

A computed field is a value per row that no document stores and no consumer code computes:
the value of a tag by its prefix, or whether a predicate of the rules language holds on the
row's payload. An order sorts a list the row shows by a declared order of its values."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from sldb.core.rules_language.predicate_parser import parse_predicate


class ViewComputed(BaseModel):
    """One computed field: exactly one of `tag_prefix` and `expr`."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(description="Row field the value goes under; it replaces a field of that name.")
    tag_prefix: str = Field(default="", description="`owner:` gives `ana` from the tag `owner:ana` of the payload's `tags` (the first that matches; None when none does).")
    expr: str = Field(default="", description="A predicate of the rules language on the row's payload; the value is whether it holds (`true`/`false`).")

    @field_validator("name", "tag_prefix", "expr")
    @classmethod
    def _stripped(cls, value: str) -> str:
        return value.strip()

    @model_validator(mode="after")
    def _one_source(self) -> "ViewComputed":
        if not self.name:
            raise ValueError("a computed field needs a name")
        if bool(self.tag_prefix) == bool(self.expr):
            raise ValueError(f"computed field {self.name!r} needs exactly one of tag_prefix and expr")
        if self.expr:
            try:
                parse_predicate(self.expr)
            except ValueError as exc:
                raise ValueError(f"computed field {self.name!r}: expr does not parse: {exc}") from exc
        return self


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
