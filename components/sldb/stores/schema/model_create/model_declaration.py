"""A model declaration: the JSON payload of a model, and the checks of its fields and of the
field names its attributes cite."""

from __future__ import annotations

import re
from typing import Any

from pydantic import BaseModel, Field

from sldb.stores.schema.model_create.field_decl import FieldDecl
from sldb.core.exceptions import SLDBModelError


class ModelDeclaration(BaseModel):
    """A model declared as data: what `create_model` generates, writes and registers."""

    name: str = Field(description="CamelCase model name; the class and file name derive from it.")
    fields: list[dict[str, Any]] = Field(description="`{name, type, description, required?, default?, enum?}` per field.")
    template: str | None = Field(default=None, description="The Markdown template; None renders one section per field.")
    base: str | None = Field(default=None, description="A registered model (or a `module:Class` reference) the new one extends; None extends StructuredNLDoc.")
    containment: dict[str, list[str]] | None = Field(default=None, description="Visual containment: field -> allowed target models.")
    references: list[str] | None = Field(default=None, description="Fields holding doc ids that are not containment.")
    compositions: dict[str, dict] | None = Field(default=None, description="Compositions: name -> spec.")
    semantics: dict[str, list[str]] | None = Field(default=None, description="The model's semantic mapping.")
    authority: str | None = Field(default=None, description='Model authority ("generated", "authored", ...).')
    family: str | None = Field(default=None, description="The model's family (`__family__`).")
    example: dict[str, Any] | None = Field(default=None, description="Values the generated model is checked with, over the made-up ones: what a base's validators require (a lifecycle status, say).")

    def attributes(self) -> dict[str, Any]:
        """The class attributes the generated module declares beyond fields and template."""
        return {"containment": self.containment, "references": self.references, "compositions": self.compositions,
                "semantics": self.semantics, "authority": self.authority, "family": self.family}


def declared_fields(name: str, fields: list) -> tuple[FieldDecl, ...]:
    """The declared fields as FieldDecl; the name must be CamelCase and the fields unique."""
    if not re.fullmatch(r"[A-Z][A-Za-z0-9]*", name or ""):
        raise SLDBModelError(f"model name {name!r} is not a CamelCase identifier")
    decls = tuple(FieldDecl.of(f) for f in fields or [])
    if not decls:
        raise SLDBModelError("a model needs at least one field")
    if len({d.name for d in decls}) < len(decls):
        raise SLDBModelError("two fields with the same name")
    return decls


def check_field_names(attr: str, cited: list | dict | None, known: set[str], model: str) -> None:
    """Every field named by containment or references must exist in the model."""
    for f in cited or []:
        if f not in known:
            raise SLDBModelError(f"Field '{f}' in {attr} does not exist in model '{model}'.")


def check_compositions(compositions: dict | None, known: set[str], template: str | None) -> None:
    """Each composition names a known source field and, with a template, its render marker."""
    for comp_name, spec in (compositions or {}).items():
        if not isinstance(spec, dict):
            raise SLDBModelError(f"Composition '{comp_name}' must be a dict.")
        src = spec.get("source_field")
        if not src or src not in known:
            raise SLDBModelError(f"Composition '{comp_name}' references unknown source field '{src}'.")
        if template is not None and f"⸢render•{comp_name}⸥" not in template:
            raise SLDBModelError(f"Composition '{comp_name}' requires marker '⸢render•{comp_name}⸥' in template.")
