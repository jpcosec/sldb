"""Compose one document, expanding its transclusions, against a store."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.stores.store_argument import store_path_of
from sldb.links.composer import compose_document as _compose_document


def compose_document(path: str | Path, store: str | Path | Any | None = None, *, section: str | None = None, links_base: Path | None = None) -> dict:
    """`sldb.links.compose_document` of `path` against `store` (a store path or location).

    Included documents lose their frontmatter; only the root keeps its own.
    """
    store_path = store_path_of(store) if store is not None else None
    return _compose_document(Path(path), store_path, section=section, links_base=links_base)
