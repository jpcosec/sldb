"""`state_model`."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from sldb.models.notation.diagram_specs.base.doc_ref import DocRef
from sldb.models.notation.diagram_specs.base.extensions import move_extensions
from sldb.models.notation.diagram_specs.state.state_descriptions import (
    DONEDATA_DESCRIPTION,
    EXTENSIONS_DESCRIPTION,
    FINAL_DESCRIPTION,
    HISTORY_DESCRIPTION,
    INITIAL_DESCRIPTION,
    ONENTRY_DESCRIPTION,
    ONEXIT_DESCRIPTION,
    PARALLEL_DESCRIPTION,
)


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
        description=INITIAL_DESCRIPTION
    )
    parallel: bool = Field(
        default=False,
        description=PARALLEL_DESCRIPTION
    )
    final: bool = Field(
        default=False,
        description=FINAL_DESCRIPTION
    )
    donedata: dict[str, Any] | str | None = Field(
        default=None,
        description=DONEDATA_DESCRIPTION
    )
    history: Literal["shallow", "deep"] | None = Field(
        default=None,
        description=HISTORY_DESCRIPTION
    )
    onentry: list[str] = Field(
        default_factory=list,
        description=ONENTRY_DESCRIPTION
    )
    onexit: list[str] = Field(
        default_factory=list,
        description=ONEXIT_DESCRIPTION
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
