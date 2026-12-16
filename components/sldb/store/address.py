"""One address of the grammar in docs/addressability_model.md, as an immutable value."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Address:
    """A parsed address: store, space, and the segments of exactly one of its forms."""

    store: str | None = None
    space: str = "st"
    model: str | None = None
    family: bool = False
    document: str | None = None
    field_path: tuple[str, ...] = ()
    model_field: str | None = None
    section: str | None = None
    tag: str | None = None

    @property
    def kind(self) -> str:
        """What the address names: store, model, model_field, document, value, section or semantic."""
        if self.space == "se":
            return "semantic"
        if self.model_field is not None:
            return "model_field"
        if self.section is not None:
            return "section"
        if self.field_path:
            return "value"
        return "document" if self.document is not None else "model" if self.model is not None else "store"

    @property
    def is_pattern(self) -> bool:
        """Whether the address names a set by family or wildcard instead of one thing."""
        parts = (self.document or "", self.tag or "", *self.field_path)
        return self.family or any("*" in part or "?" in part for part in parts)
