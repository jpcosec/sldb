"""What `retire_document` deleted, and why."""

from __future__ import annotations

from pydantic import BaseModel, Field


class RetireReport(BaseModel):
    """A retired document: its export id and former path, the reason, the journal batch and the prose that still mentions it."""

    document: str = Field(description="Export id of the deleted document (`Model:name`).")
    path: str = Field(description="Project-relative path the document had.")
    reason: str = Field(description="Why it was deleted, as given.")
    batch_id: str | None = Field(default=None, description="The write-journal batch of the deletion (undo it with that batch's inverse).")
    mentions: list[str] = Field(default_factory=list, description="Where prose still mentions the document; mentions do not block a retirement.")
