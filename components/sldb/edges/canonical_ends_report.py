"""What `canonicalize_relation_ends` changed (AD08)."""

from __future__ import annotations

from pydantic import BaseModel, Field

from sldb.edges.canonical_end_change import EndChange


class CanonicalEndsReport(BaseModel):
    """What `canonicalize_relation_ends` changed, or would change without `applied`."""

    applied: bool = Field(description="True when the changes were written.")
    changed: list[EndChange] = Field(default_factory=list, description="Every end rewritten, in document order.")
