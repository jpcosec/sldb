"""One field of a registered model, as `describe_model` lists it."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ModelFieldSummary(BaseModel):
    """A model field's name, type and meaning."""

    name: str = Field(description="Field name as it appears in document payloads.")
    annotation: str = Field(description="Full declared type of the field, arguments included (e.g. `list[Sub]`, `dict[str, Sub]`).")
    required: bool = Field(description="Whether a payload must provide the field (it has no default).")
    description: str = Field(description="The field's declared description; empty when it has none.")
