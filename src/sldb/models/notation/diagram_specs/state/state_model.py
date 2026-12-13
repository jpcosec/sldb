"""`state_model`."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from sldb.models.notation.diagram_specs.base.doc_ref import DocRef
from sldb.models.notation.diagram_specs.base.extensions import move_extensions


def _as_list(value: Any) -> Any:
    """Un `onentry`/`onexit` escrito como un solo string pasa a lista de un elemento."""
    return [value] if isinstance(value, str) else value


class StateModel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(description="Stable state identifier referenced by transitions.")
    label: str = Field(description="Display label rendered for the state.")
    contains: list[str] | None = Field(default=None, description="Optional child states for composite (nested) states.")
    initial: str | None = Field(
        default=None,
        description=(
            "Optional initial child state of this composite (SCXML `initial` attribute): the child in "
            "`contains` entered when the composite is entered without a specific target. SCXML has no "
            "single initial on a `parallel` state (all its regions are entered), and the diagram-level "
            "`data.initial` remains the initial of the top-level region."
        ),
    )
    parallel: bool = Field(
        default=False,
        description=(
            "SCXML `parallel`: this composite's `contains` are orthogonal regions that are all active at "
            "once (each region is a child state, usually composite with its own `initial`), instead of "
            "the alternative children of an ordinary composite state. A parallel state has no `initial`."
        ),
    )
    final: bool = Field(
        default=False,
        description=(
            "SCXML `final`: this is a final state (can only be a leaf; its result goes in `donedata` "
            "instead of being glued onto the label). A state with no outgoing transition and no "
            "`final` flag keeps validating as a final state as before."
        ),
    )
    donedata: dict[str, Any] | str | None = Field(
        default=None,
        description=(
            "Optional result carried when this `final` state is reached (SCXML `donedata`): a string "
            "for the plain result or a mapping of named values (SCXML `<param>`s), e.g. "
            "`{outcome: ready}`. Only meaningful together with `final: true`."
        ),
    )
    history: Literal["shallow", "deep"] | None = Field(
        default=None,
        description=(
            "SCXML `history` state: `shallow` (re-enter the last direct child) or `deep` (re-enter the "
            "last active descendant configuration). A history state is a leaf pseudostate contained by "
            "the composite whose configuration it restores; a transition may target it."
        ),
    )
    onentry: list[str] = Field(
        default_factory=list,
        description=(
            "Optional actions executed when entering this state (SCXML `onentry` executable content), "
            "as opaque strings in order; a single string is accepted and normalized to a one-item list."
        ),
    )
    onexit: list[str] = Field(
        default_factory=list,
        description=(
            "Optional actions executed when exiting this state (SCXML `onexit` executable content), "
            "as opaque strings in order; a single string is accepted and normalized to a one-item list."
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
            "Project annotations: every state key that starts with `x-`, kept as written (renderers "
            "ignore them). Any other unknown key in a state is an error."
        ),
    )

    @model_validator(mode="before")
    @classmethod
    def _extensions(cls, value: Any) -> Any:
        value = move_extensions(value)
        if isinstance(value, dict):
            value = dict(value)
            for key in ("onentry", "onexit"):
                if key in value:
                    value[key] = _as_list(value[key])
        return value
