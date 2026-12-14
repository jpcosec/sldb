"""One exported document page of `export_static_site`."""

from __future__ import annotations

from pydantic import BaseModel, Field


class StaticSitePage(BaseModel):
    """One exported document page: its document, the page view that resolved it (empty when
    no page view matched it) and its path relative to the output directory."""

    export_id: str = Field(description="Export id of the document (`Model:name`).")
    model: str = Field(description="Model of the document.")
    name: str = Field(description="Name of the document within its model.")
    title: str = Field(description="Title shown on the page (the payload's `title`, else the name).")
    url: str = Field(description="Page path relative to the output directory.")
    view: str = Field(default="", description="Page view that resolved the document, or empty.")
