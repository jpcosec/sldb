"""The document and text primitives as methods of `PrimitiveOps` (mixed in by `ops`): delegate to `documents`."""

from __future__ import annotations

from typing import Any

from . import documents


class DocumentsOpsMixin:
    """Documents, text extraction/rendering and text search, over `documents`."""

    def documents_read(self, request: dict[str, Any]) -> dict[str, Any]:
        """Read one document: payload, Markdown or AST, optionally only some parts."""
        return self._call("documents_read", documents.documents_read, request)

    def documents_write(self, request: dict[str, Any]) -> dict[str, Any]:
        """Write a document's whole payload, creating it when untracked."""
        return self._call("documents_write", documents.documents_write, request)

    def documents_patch(self, request: dict[str, Any]) -> dict[str, Any]:
        """Set/remove dotted field paths of a tracked document."""
        return self._call("documents_patch", documents.documents_patch, request)

    def documents_untrack(self, request: dict[str, Any]) -> dict[str, Any]:
        """Detach a document from the store; its file stays."""
        return self._call("documents_untrack", documents.documents_untrack, request)

    def documents_delete(self, request: dict[str, Any]) -> dict[str, Any]:
        """Retire a document (needs `confirm`; the file only with `remove_file`)."""
        return self._call("documents_delete", documents.documents_delete, request)

    def text_extract(self, request: dict[str, Any]) -> dict[str, Any]:
        """Extract a payload from Markdown text under a model, without a store."""
        return self._call("text_extract", documents.text_extract, request)

    def text_render(self, request: dict[str, Any]) -> dict[str, Any]:
        """Render a payload to Markdown under a model, without writing."""
        return self._call("text_render", documents.text_render, request)

    def search_text(self, request: dict[str, Any]) -> dict[str, Any]:
        """Search text in the store records or in the project files."""
        return self._call("search_text", documents.search_text, request)
