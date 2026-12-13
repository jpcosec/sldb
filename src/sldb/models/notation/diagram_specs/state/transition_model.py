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
        description=(
            "SCXML section 3.5 attribute `event` of <transition>: the event descriptor(s) that enable "
            "the transition (a space-separated list in the standard). `on` is accepted as a legacy sldb "
            "alias on input. Absent is an eventless transition: it fires whenever `cond` holds, with no "
            "event matched."
        ),
    )
    type: Literal["external", "internal"] = Field(
        default="external",
        description=(
            "SCXML transition `type`: `external` (default; exiting and re-entering the source if the "
            "target is inside it changes active configuration) or `internal` (the source state is not "
            "exited nor re-entered; only valid from a composite state to one of its descendants)."
        ),
    )
    cond: str | None = Field(
        default=None,
        validation_alias=AliasChoices("cond", "guard"),
        serialization_alias="cond",
        description=(
            "SCXML section 3.5 attribute `cond` of <transition>: the boolean guard expression that must "
            "hold for the transition to be taken (in the machine's datamodel in the standard; here an "
            "opaque label). `guard` is accepted as a legacy sldb alias on input and in attributes."
        ),
    )
    action: str | None = Field(
        default=None, description="Optional action executed during the transition."
    )
    trigger_type: str | None = Field(
        default=None,
        description=(
            "sldb extension requested by consumers, not a term of the SCXML standard. Optional declared "
            "kind of trigger, e.g. `message`, `data_event`, `timer` or `api`: what kind of thing raises "
            "`event` (or satisfies `cond`, for an eventless transition). Free vocabulary, declared as an "
            "attribute instead of being glued onto `event`."
        ),
    )
    decider: str | None = Field(
        default=None,
        description=(
            "sldb extension requested by consumers, not a term of the SCXML standard. Optional declared "
            "decider of the transition, e.g. `llm`, `classifier`, `rule` or `person`: who or what "
            "evaluates `cond` and takes the transition. Free vocabulary."
        ),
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
        description=(
            "Project annotations: every transition key that starts with `x-`, kept as written "
            "(renderers ignore them). Any other unknown key in a transition is an error."
        ),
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
