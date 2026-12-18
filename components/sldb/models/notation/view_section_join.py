"""`joins` of a `ViewDoc` section: a list of references held by a row resolved against another section's rows."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_serializer, model_validator

from sldb.models.notation.view_section_join_also import ViewJoinAlso


class ViewJoin(BaseModel):
    """`from_field` (a list of references: export id, address, name, path, file stem, a payload
    `id`, or what follows the last `:`) resolved against the rows of `section`, under `as`.
    `over` is `self` (the row) or a row field holding a list of mappings (each mapping is joined;
    its `id`, else `name`, is what `back_by` matches). `back_by` then adds, by path and without
    repeating, the rows of `section` whose field `back_by` equals that id. A reference that
    resolves to nothing is dropped with `unresolved: skip`; with `error` it stays as
    `{ref, resolved: false}` and the row gets `{reference, cause}` in `errors`. `complete` names a
    boolean field of the joined rows: each mapping (or the row) gets it true when every entry has it."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    over: str = Field(default="self", description="`self`, or a row field holding a list of mappings to join one by one.")
    from_field: str = Field(description="Field (of the row, or of each mapping) holding the list of references.")
    section: str = Field(description="Key of the section whose rows resolve the references.")
    as_: str = Field(alias="as", description="Key the joined entries go under.")
    back_by: str = Field(default="", description="Field of `section`'s rows naming the mapping's id: those rows are added after the references.")
    unresolved: Literal["error", "skip"] = Field(default="error", description="What a reference that resolves to nothing becomes.")
    error: str = Field(default="{as} reference does not resolve: {ref}", description="The `cause` of an unresolved reference; `{as}` and `{ref}` are filled.")
    complete: str = Field(default="", description="Boolean field of the joined rows; the mapping (or row) gets it true when every entry has it.")
    source: str = Field(default="", description="Value of `source` on each entry the references give.")
    also: ViewJoinAlso | None = Field(default=None, description="More references from the first row of another section, added after these unless already present.")

    @field_validator("over", "from_field", "section", "as_", "back_by", "complete", "source")
    @classmethod
    def _stripped(cls, value: str) -> str:
        return value.strip()

    @model_validator(mode="after")
    def _named(self) -> "ViewJoin":
        if not (self.from_field and self.section and self.as_.isidentifier()):
            raise ValueError("a join needs from_field, section and an identifier as `as`")
        return self

    @model_serializer(mode="wrap")
    def _as_declared(self, handler) -> dict[str, Any]:
        dumped = handler(self)
        dumped["as"] = dumped.pop("as_", self.as_)
        return {key: value for key, value in dumped.items() if value not in ("", None) or key in ("from_field", "section", "as")}
