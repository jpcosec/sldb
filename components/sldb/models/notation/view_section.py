"""One section of a composed `ViewDoc` (GD25): which documents, which fields, and what each row carries."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_serializer, model_validator

from sldb.models.notation.view_section_computed import ViewComputed
from sldb.models.notation.view_section_join import ViewJoin
from sldb.models.notation.view_section_order import ViewOrder
from sldb.models.notation.view_section_within import ViewWithin
from sldb.models.notation.view_section_parts import ViewEdge, normalize_names
from sldb.models.notation.view_section_transitions import normalize_transitions


class ViewSection(BaseModel):
    """`select` chooses the rows (a selector of `select_documents`, `{param}` allowed in its
    values); `fields` says which fields each row shows (`*` = every projected field; a named
    field the projection lacks, nested models included, is read from the document); `edges`, `rules`
    and `transitions` add neighbours, findings and the holding and blocked edges; `group_by`
    groups the rows, in the order of `group_order`; `computed` adds fields no document stores
    and `order` sorts a list field by a declared order; `within` puts the rows inside the rows
    of another section."""

    model_config = ConfigDict(extra="forbid")

    key: str = Field(description="The section's key in the result; unique within the view.")
    select: dict[str, Any] = Field(description="Selector keys (`ref`, `prefix`, `path_glob`, `model`, `where`, `include_linked`); `{param}` in a value is filled when the view runs.")
    fields: list[str] = Field(default_factory=lambda: ["*"], description="Projected fields each row returns; `*` = every projected field.")
    edges: list[ViewEdge] = Field(default_factory=list, description="Neighbours to add to each row, one key per entry: ids, or `{export_id, version, fields}` when the entry declares `fields`.")
    group_by: str = Field(default="", description="Field the rows are grouped by; empty = no groups.")
    group_order: list[str] = Field(default_factory=list, description="Order of the groups' values; other values follow, sorted.")
    rules: list[str] = Field(default_factory=list, description="Names of RuleDocs evaluated on each row (`findings`).")
    computed: list[ViewComputed] = Field(default_factory=list, description="Fields computed per row: `{name, tag_prefix}` (a tag's value) or `{name, expr}` (whether a rules-language predicate holds).")
    order: list[ViewOrder] = Field(default_factory=list, description="`{field, order}`: a list field of each row sorted by the declared order of its values.")
    within: ViewWithin | None = Field(default=None, description="`{section, by | relation}`: the rows go inside each row of that section, under this section's key; a row without a parent stays in `orphans`.")
    joins: list[ViewJoin] = Field(default_factory=list, description="Lists of references a row holds, resolved against another section's rows (`sldb.views.view_joins`).")
    transitions: dict[str, Any] | None = Field(default=None, description="`{from_field, relation, from_model?, gates?}`: the edges leaving the node `from_field` names (qualified by `from_model` when bare), along one relation or a list: holding, blocked and waiting; `gates: <key>` also merges them into one list of gates, one per relation in the declared order (`sldb.views.view_gates`).")

    @field_validator("key", "group_by")
    @classmethod
    def _stripped(cls, value: str, info) -> str:
        if info.field_name == "key" and not value.strip():
            raise ValueError("a section needs a key")
        return value.strip()

    @field_validator("select", mode="before")
    @classmethod
    def _select(cls, value: Any) -> dict[str, Any]:
        if not isinstance(value, dict) or not value:
            raise ValueError(f"select must be a non-empty selector mapping, got {value!r}")
        return value

    @field_validator("fields", "rules", "group_order", mode="before")
    @classmethod
    def _names(cls, value: Any, info) -> list[str]:
        if value is None and info.field_name == "fields":
            return ["*"]
        return normalize_names(value, info.field_name)

    @field_validator("edges", "computed", "order", "joins", mode="before")
    @classmethod
    def _edges(cls, value: Any) -> list:
        return [] if value is None else value

    @field_validator("transitions", mode="before")
    @classmethod
    def _transitions(cls, value: Any) -> dict[str, Any] | None:
        return normalize_transitions(value)

    @model_serializer(mode="wrap")
    def _as_declared(self, handler) -> dict[str, Any]:
        """`computed`, `order`, `within` and `joins` only when declared: a section without them dumps as before."""
        dumped = handler(self)
        return {key: value for key, value in dumped.items() if key not in ("computed", "order", "within", "joins") or value}

    @model_validator(mode="after")
    def _within_ungrouped(self) -> "ViewSection":
        if self.within is not None and self.group_by:
            raise ValueError(f"section {self.key!r}: a section within another has no group_by")
        return self
