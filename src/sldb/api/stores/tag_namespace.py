"""One entry of `tag_namespaces` in `.sldb/store.yaml` (GD27, docs/architecture/tags.md).

A tag `name:value` belongs to the namespace `name` (the text before its first colon). The
namespace says whether the value's dots form a hierarchy (`hierarchical`), whether the value
places the document in a folder (`folder_axis`, read by `tag_folder`) and which documents
anchor its values (`anchored_by: {model, field}`: a local document of `model` whose `field`
is the tag). The checks run as the rule family `builtin:tag_namespace:<name>`.

What the namespace means for the people who tag is SKOS's documentation of a concept scheme:
`definition` (skos:definition), `scope_note` (skos:scopeNote: when to use it and when not) and
`examples` (skos:example, tags of the namespace). They are read, never checked against documents.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, SerializerFunctionWrapHandler, field_validator, model_serializer

from sldb.store.semantic_tags import split_namespace, tag_prefixes

ANCHOR_KEYS = ("model", "field")
ANCHOR_VALUES = ("tag", "bare")


class TagNamespace(BaseModel):
    """What a store declares of one tag namespace."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(description="The namespace: what precedes the first colon of its tags; no colon, no blank.")
    hierarchical: bool = Field(default=True, description="Whether `a.b.c` is a path whose prefixes `a` and `a.b` are tags too; false means the value is one piece, without prefixes.")
    folder_axis: bool = Field(default=False, description="Declarative: the value of a tag of this namespace is the document's folder (`tag_folder`).")
    anchored_by: dict[str, str] | None = Field(default=None, description="`{model, field, value?}`: every tag the namespace requires must be the `field` of a local document of `model` (`value: tag`, the default) or its value without the namespace (`value: bare`).")
    definition: str | None = Field(default=None, description="What a tag of the namespace says (skos:definition).")
    scope_note: str | None = Field(default=None, description="When to use the namespace and when not (skos:scopeNote).")
    examples: list[str] = Field(default_factory=list, description="Tags of the namespace that show its use (skos:example).")

    @field_validator("name")
    @classmethod
    def _is_a_namespace(cls, value: str) -> str:
        if not value.strip() or ":" in value or value != value.strip():
            raise ValueError(f"tag namespace name {value!r} must be non-blank, without colons or surrounding spaces")
        return value

    @field_validator("anchored_by")
    @classmethod
    def _names_model_and_field(cls, value: dict[str, str] | None) -> dict[str, str] | None:
        if value is not None and (set(value) - {"value"} != set(ANCHOR_KEYS) or not all(str(value[k]).strip() for k in ANCHOR_KEYS) or value.get("value", "tag") not in ANCHOR_VALUES):
            raise ValueError(f"anchored_by must be {{model, field}} with non-blank values and an optional value tag|bare, not {value!r}")
        return value

    @field_validator("examples")
    @classmethod
    def _examples_of_the_namespace(cls, value: list[str], info: Any) -> list[str]:
        name = info.data.get("name")
        wrong = [tag for tag in value if name is not None and split_namespace(tag)[0] != name]
        if wrong:
            raise ValueError(f"examples of tag namespace {name!r} must be tags of it, not {wrong!r}")
        return value

    @model_serializer(mode="wrap")
    def _without_absent_anchor(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        """A namespace dumps without the keys it leaves absent (`anchored_by`, the SKOS notes, no
        examples), as `store.yaml` is written."""
        return {key: value for key, value in handler(self).items() if value is not None and value != []}

    def required(self, tag: str) -> list[str]:
        """The tags an anchor must exist for so `tag` is placed: its value's prefixes (the
        value included) when hierarchical, else the value alone; each with the namespace."""
        value = split_namespace(tag)[1]
        values = tag_prefixes(value) if self.hierarchical else [value]
        return [f"{self.name}:{v}" for v in values]

    def anchor_tag(self, field_value: Any) -> str | None:
        """The tag an anchor document's `field` anchors: the value itself when it is a tag of
        this namespace (`value: tag`); with `value: bare`, the namespace plus the value, and
        nothing for a value already carrying `name:`, a blank one or one that is not text."""
        if not isinstance(field_value, str) or not field_value.strip():
            return None
        carried = split_namespace(field_value)[0] == self.name
        if (self.anchored_by or {}).get("value", "tag") == "bare":
            return None if carried else f"{self.name}:{field_value}"
        return field_value if carried else None


def unique_namespaces(value: list[TagNamespace]) -> list[TagNamespace]:
    """`tag_namespaces` as declared, once no name repeats (a `ValueError` naming the repeated ones)."""
    names = [namespace.name for namespace in value]
    if len(names) != len(set(names)):
        raise ValueError(f"tag_namespaces declares a name twice: {sorted(n for n in set(names) if names.count(n) > 1)}")
    return value
