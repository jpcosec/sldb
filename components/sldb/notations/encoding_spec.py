"""`EncodingSpec`: un eje del documento a una propiedad visual, sin producto cruzado de glifos."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from sldb.notations.notation_constants import ENCODING_PROPERTIES, SHAPES, STROKE_STYLES


def _map_keys(value: Any) -> Any:
    """Las claves de `map` como texto: en YAML pueden ser numeros o booleanos."""
    if not isinstance(value, dict):
        return value
    return {str(k).lower() if isinstance(k, bool) else str(k): v for k, v in value.items()}


class EncodingSpec(BaseModel):
    """`field` del documento -> `property` visual via `map`; se aplica sobre el glifo base."""

    model_config = ConfigDict(extra="forbid")

    field: str
    property: Literal["shape", "fill", "stroke", "stroke_style"]
    map: dict[str, Any] = Field(min_length=1)

    @field_validator("field")
    @classmethod
    def _field(cls, v: str) -> str:
        if not isinstance(v, str) or not v.strip():
            raise ValueError("encoding field must be a non-empty field name")
        return v.strip()

    @field_validator("map", mode="before")
    @classmethod
    def _map(cls, v: Any) -> Any:
        return _map_keys(v)

    @model_validator(mode="after")
    def _tokens(self) -> "EncodingSpec":
        """Los tokens de `shape` y `stroke_style` pertenecen al vocabulario cerrado."""
        if self.property == "shape" and any(str(t) not in SHAPES for t in self.map.values()):
            raise ValueError(f"encoding shape tokens must be in {', '.join(SHAPES)}")
        if self.property == "stroke_style" and any(t not in STROKE_STYLES for t in self.map.values()):
            raise ValueError(f"encoding stroke_style tokens must be in {', '.join(STROKE_STYLES)}")
        if self.property not in ENCODING_PROPERTIES:  # pragma: no cover - lo fija el Literal
            raise ValueError(f"encoding property {self.property!r} is not supported")
        return self
