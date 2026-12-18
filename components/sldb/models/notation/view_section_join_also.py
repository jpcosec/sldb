"""`also` of a `ViewDoc` join: references read from the first row of another section, added after the row's own."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ViewJoinAlso(BaseModel):
    """The section whose first row holds more references (`from_field`), resolved like the row's
    own and added after them unless already there, each marked with `source`."""

    model_config = ConfigDict(extra="forbid")

    section: str = Field(description="Key of the section whose first row holds the references.")
    from_field: str = Field(description="Field of that row with the list of references.")
    source: str = Field(default="", description="Value of `source` on each entry added this way.")

    @field_validator("section", "from_field", "source")
    @classmethod
    def _stripped(cls, value: str) -> str:
        return value.strip()
