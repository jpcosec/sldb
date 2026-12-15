"""One model a package declares: its name, its `module:ClassName` reference and whether it is
the canonical owner of that name (`PackageDeclaration.models`)."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator


class PackageModel(BaseModel):
    """One model the package registers: a `module:Class` reference. `canonical` marks it
    as the canonical model of its family, as `sldb models add --canonical` does."""

    model_config = ConfigDict(extra="forbid")

    ref: str = Field(description="`module:ClassName` reference of a StructuredNLDoc subclass.")
    canonical: bool = Field(default=False, description="Whether this is the canonical model of its family.")

    @property
    def name(self) -> str:
        """The model name documents are tracked under: the class name."""
        return self.ref.rsplit(":", 1)[-1]

    @field_validator("ref")
    @classmethod
    def _ref_shape(cls, value: str) -> str:
        module, sep, klass = value.partition(":")
        if not sep or not module or not klass or not klass.isidentifier():
            raise ValueError(f"a package model is written module:Class, not {value!r}")
        return value
