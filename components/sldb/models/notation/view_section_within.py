"""`within` of a `ViewDoc` section (GD25): its rows go inside the rows of another section."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_serializer, model_validator


class ViewWithin(BaseModel):
    """The parent section and how a row reaches its parent: exactly one of `by` (a field of
    the row holding the parent's export id or name, or a list of them) and `relation` (the
    row's outgoing edges of that relation type)."""

    model_config = ConfigDict(extra="forbid")

    section: str = Field(description="Key of the section whose rows hold this section's rows.")
    by: str = Field(default="", description="Field of the row naming its parent (`Phase:p1` or `p1`; a list names several).")
    relation: str = Field(default="", description="Relation type of the row's outgoing edges that reach its parent.")

    @field_validator("section", "by", "relation")
    @classmethod
    def _stripped(cls, value: str) -> str:
        return value.strip()

    @model_validator(mode="after")
    def _one_join(self) -> "ViewWithin":
        if not self.section:
            raise ValueError("within needs a section")
        if bool(self.by) == bool(self.relation):
            raise ValueError("within needs exactly one of by and relation")
        return self

    @model_serializer(mode="wrap")
    def _as_declared(self, handler) -> dict[str, Any]:
        dumped = handler(self)
        return {key: value for key, value in dumped.items() if key == "section" or value}
