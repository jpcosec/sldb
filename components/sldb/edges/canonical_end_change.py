"""One RelationDoc end rewritten to its canonical address by `canonicalize_relation_ends` (AD08)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class EndChange(BaseModel):
    """One RelationDoc end rewritten (or to be rewritten) to its canonical address."""

    document: str = Field(description="Export id of the RelationDoc (`RelationDoc:<name>`).")
    field: str = Field(description="`source_id` or `target_id`.")
    before: str = Field(description="The end as written.")
    after: str = Field(description="Its canonical address.")
