"""`transition_model`: la transicion de un diagrama `state`, con los nombres de SCXML.

Se toman los terminos de la semantica de SCXML 1.0 (W3C Recommendation 2015-09-01,
https://www.w3.org/TR/2015/REC-scxml-20150901/), namespace
`http://www.w3.org/2005/07/scxml#`, no su XML ejecutable: `<script>`, `<invoke>` y
`<send>` quedan fuera, igual que en kimun (`vocab/scxml`). Los atributos de la
transicion son los del estandar (`event`, `cond`, `type`); `on` y `guard` se siguen
aceptando al entrar como alias heredados y `trigger_type`/`decider` son extensiones
de sldb pedidas por consumidores, no terminos de SCXML.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, model_validator

from sldb.models.notation.diagram_specs.base.doc_ref import DocRef
from sldb.models.notation.diagram_specs.base.extensions import move_extensions
from sldb.models.notation.diagram_specs.state.transition_descriptions import (
    COND_DESCRIPTION,
    DECIDER_DESCRIPTION,
    EVENT_DESCRIPTION,
    EXTENSIONS_DESCRIPTION,
    TRIGGER_TYPE_DESCRIPTION,
    TYPE_DESCRIPTION,
)


class TransitionModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="forbid")
    from_: str = Field(
        alias="from", description="Source state identifier for the transition."
    )
    to: str = Field(description="Destination state identifier for the transition.")
    event: str | None = Field(
        default=None,
        validation_alias=AliasChoices("event", "on"),
        serialization_alias="event",
        description=EVENT_DESCRIPTION
    )
    type: Literal["external", "internal"] = Field(
        default="external",
        description=TYPE_DESCRIPTION
    )
    cond: str | None = Field(
        default=None,
        validation_alias=AliasChoices("cond", "guard"),
        serialization_alias="cond",
        description=COND_DESCRIPTION
    )
    action: str | None = Field(
        default=None, description="Optional action executed during the transition."
    )
    trigger_type: str | None = Field(
        default=None,
        description=TRIGGER_TYPE_DESCRIPTION
    )
    decider: str | None = Field(
        default=None,
        description=DECIDER_DESCRIPTION
    )
    atoms: list[str] = Field(
        default_factory=list,
        description="Optional atom ids (desk/atoms) that explain this element; the catalog shows exactly these instead of fuzzy matching.",
    )
    refs: list[DocRef] = Field(
        default_factory=list,
        description="Optional sldb document refs `Model:name` (or `store:Model:name` for a linked store) this element points at; the catalog resolves and lists them.",
    )
    extensions: dict[str, Any] = Field(
        default_factory=dict,
        description=EXTENSIONS_DESCRIPTION
    )

    @property
    def on(self) -> str | None:
        """Legacy alias of `event` (SCXML), kept for existing readers."""
        return self.event

    @property
    def guard(self) -> str | None:
        """Legacy alias of `cond` (SCXML), kept for existing readers."""
        return self.cond

    @model_validator(mode="before")
    @classmethod
    def _extensions(cls, value: Any) -> Any:
        return move_extensions(value)
