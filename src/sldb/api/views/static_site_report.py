"""What `export_static_site` wrote: the cover view, one page per document, every file."""

from __future__ import annotations

from pydantic import BaseModel, Field

from sldb.api.views.static_site_page import StaticSitePage

__all__ = ["StaticSitePage", "StaticSiteReport"]


class StaticSiteReport(BaseModel):
    """The result of an export: where it went, which view was the cover and what was written."""

    output: str = Field(description="Output directory, as given to the export.")
    cover: str = Field(description="Name of the cover view.")
    pages: list[StaticSitePage] = Field(description="One page per document of the cover, in cover order.")
    files: list[str] = Field(description="Every file written, relative to the output directory, sorted.")
