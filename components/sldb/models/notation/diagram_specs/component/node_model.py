"""`node_model`."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

from sldb.models.notation.diagram_specs.base.doc_ref import DocRef
from sldb.models.notation.diagram_specs.base.extensions import move_extensions


class NodeModel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    label: str | None = Field(
        default=None, description="Optional display name for the component node."
    )
    kind: str = Field(
        default="core", description="Semantic category for the component."
    )
    contains: list[str] = Field(
        default_factory=list,
        description="Identifiers of nested components contained by this node.",
    )
    atoms: list[str] = Field(
        default_factory=list,
        description="Optional atom ids (desk/atoms) that explain this element; the catalog shows exactly these instead of fuzzy matching.",
    )
    refs: list[DocRef] = Field(
        default_factory=list,
        description="Optional sldb document refs `Model:name` (or `store:Model:name` for a linked store) this element points at; the catalog resolves and lists them.",
    )
    href: str | None = Field(
        default=None,
        description="Optional URL the node opens when clicked; the mermaid renderer emits it as a `click` line.",
    )
    partition: str | None = Field(
        default=None,
        description="Optional partition (lane) the node belongs to, such as a layer or group name; a `partition-lanes` layout can read it via `layout.by`. Like activity steps, it travels to the SpecNodeDoc as `data.partition`.",
    )
    extensions: dict[str, Any] = Field(
        default_factory=dict,
        description=(
            "Project annotations: every node key that starts with `x-` (`x-capa`, `x-grupo`), kept as "
            "written (renderers ignore them, but a `partition-lanes` layout can read one via `layout.by`). "
            "Any other unknown key in a node is an error."
        ),
    )

    @model_validator(mode="before")
    @classmethod
    def _extensions(cls, value: Any) -> Any:
        return move_extensions(value)
