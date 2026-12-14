"""Documents and text primitives: reading in `documents_read`, writing in `documents_write`, text in `text_primitives`."""

from __future__ import annotations

from .documents_read import documents_read
from .documents_write import documents_delete, documents_patch, documents_untrack, documents_write
from .text_primitives import search_text, text_extract, text_render

__all__ = ["documents_delete", "documents_patch", "documents_read", "documents_untrack", "documents_write", "search_text", "text_extract", "text_render"]
