"""AnnotationDoc: a note on any document of the store, after the W3C Web Annotation model.

`target` is the export id `Model:name` of the annotated document (a declared reference, so the
graph sees an edge `AnnotationDoc -> target`); `selector_field` (a field name, the structural
selector) or `selector_exact` (a TextQuoteSelector `exact`) narrow it, never both. `body` is
Markdown, `motivation` one of the Web Annotation motivations. Whether the target exists is a
cross-document fact: `sldb.edges.annotations.create_annotation` checks it where sldb resolves
references (`resolve_target`).
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import Field, field_validator, model_validator

from sldb.models.structured_doc import StructuredNLDoc

Motivation = Literal["assessing", "bookmarking", "classifying", "commenting", "describing", "editing", "highlighting", "identifying", "linking", "moderating", "questioning", "replying", "tagging"]


class AnnotationDoc(StructuredNLDoc):
    """One annotation: who said what (`body`) about which document (`target`), why, and its status."""

    __semantics__ = {"type": ["annotation"]}
    __references__ = ["target"]
    __template__ = """---
target: ⸢rev•target⸥
selector_field: ⸢rev•selector_field⸥
selector_exact: ⸢rev•selector_exact⸥
creator: ⸢rev•creator⸥
created: ⸢rev•created⸥
motivation: ⸢rev•motivation⸥
status: ⸢rev•status⸥
---

# ⸢rev•title⸥

## Body

⸢rev,markdown•body⸥
""".strip()

    title: str = Field(description="Short heading of the annotation, shown as the H1.")
    target: str = Field(min_length=1, description="Export id `Model:name` of the annotated document.")
    selector_field: str = Field(default="", description="Name of the target's field the annotation is about; empty when it is about the whole document.")
    selector_exact: str = Field(default="", description="Quoted text of the target the annotation is about (Web Annotation TextQuoteSelector `exact`); empty when none.")
    body: str = Field(min_length=1, description="The annotation text, Markdown.")
    creator: str = Field(min_length=1, description="Who wrote the annotation.")
    created: str = Field(description="ISO 8601 moment of creation.")
    motivation: Motivation = Field(default="commenting", description="Why the annotation was made (a W3C Web Annotation motivation).")
    status: Literal["open", "resolved"] = Field(default="open", description="`open` until someone resolves it.")

    @field_validator("created")
    @classmethod
    def _iso_moment(cls, value: str) -> str:
        datetime.fromisoformat(value)
        return value

    @model_validator(mode="after")
    def _one_selector(self) -> AnnotationDoc:
        if self.selector_field and self.selector_exact:
            raise ValueError("an annotation has a field selector or a quoted-text selector, not both")
        return self
