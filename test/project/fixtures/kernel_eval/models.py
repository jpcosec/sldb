"""Synthetic StructuredNLDoc hierarchy for evaluating sldb against kimun."""

from __future__ import annotations

from typing import ClassVar

from pydantic import Field, field_validator

from sldb.models.structured_doc import StructuredNLDoc


class WorkItemDoc(StructuredNLDoc):
    """Base synthetic item with inheritance, references, and a contract validator."""

    __authority__: ClassVar[str] = "authored"
    __semantics__: ClassVar[dict[str, list[str]]] = {
        "type": ["eval", "work_item"],
        "workspace": ["synthetic"],
    }
    __references__: ClassVar[list[str]] = ["depends_on"]
    __reference_models__: ClassVar[dict[str, list[str]]] = {
        "depends_on": ["WorkItemDoc", "SpecTaskDoc"],
    }
    __contract__: ClassVar[list[str]] = ["id", "title", "status", "depends_on"]
    __template__: ClassVar[str] = (
        "---\n"
        "id: ⸢rev•id⸥\n"
        "status: ⸢rev•status⸥\n"
        "tags: ⸢rev•tags⸥\n"
        "depends_on: ⸢rev•depends_on⸥\n"
        "---\n\n"
        "# ⸢rev•title⸥\n\n"
        "## Summary\n\n"
        "⸢optrev•summary⸥\n"
    )

    id: str = Field(description="Stable synthetic item identifier.")
    title: str = Field(description="Short action-oriented title.")
    status: str = Field(default="open", description="Lifecycle state: open, active, or closed.")
    tags: list[str] = Field(default_factory=list, description="Semantic tags.")
    depends_on: list[str] = Field(default_factory=list, description="Referenced WorkItemDoc ids.")
    summary: str = Field(default="", description="Optional short summary.")

    @field_validator("status", mode="before")
    @classmethod
    def _normalize_status(cls, value: object) -> str:
        text = str(value or "open").strip().lower()
        return text or "open"


class SpecTaskDoc(WorkItemDoc):
    """Derived synthetic task adding goal, owner, and review fields."""

    __semantics__: ClassVar[dict[str, list[str]]] = {
        "type": ["eval", "work_item", "task"],
        "workspace": ["synthetic"],
    }
    __contract__: ClassVar[list[str]] = ["id", "title", "status", "goal", "depends_on"]
    __template__: ClassVar[str] = (
        "---\n"
        "id: ⸢rev•id⸥\n"
        "status: ⸢rev•status⸥\n"
        "owner: ⸢rev•owner⸥\n"
        "tags: ⸢rev•tags⸥\n"
        "depends_on: ⸢rev•depends_on⸥\n"
        "---\n\n"
        "# ⸢rev•title⸥\n\n"
        "## Goal\n\n"
        "⸢rev•goal⸥\n\n"
        "## Summary\n\n"
        "⸢optrev•summary⸥\n"
    )

    goal: str = Field(description="Observable goal of the synthetic task.")
    owner: str = Field(default="unassigned", description="Synthetic owner handle.")


class ReviewNoteDoc(StructuredNLDoc):
    """Synthetic review carrying a pinned doc anchor to a SpecTaskDoc."""

    __authority__: ClassVar[str] = "authored"
    __semantics__: ClassVar[dict[str, list[str]]] = {
        "type": ["eval", "review"],
        "workspace": ["synthetic"],
    }
    __doc_anchors__: ClassVar[list[str]] = ["subject"]
    __template__: ClassVar[str] = (
        "---\n"
        "id: ⸢rev•id⸥\n"
        "subject: ⸢rev•subject⸥\n"
        "verdict: ⸢rev•verdict⸥\n"
        "---\n\n"
        "# ⸢rev•title⸥\n"
    )

    id: str = Field(description="Review identifier.")
    title: str = Field(description="Review heading.")
    subject: str = Field(description="Pinned doc anchor: doc:SpecTaskDoc:<id>@sha256:<hex>.")
    verdict: str = Field(default="accepted", description="accepted or rejected.")
