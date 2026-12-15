"""JSON projection of a RuntimeDocument: the API contract serializers live here, not in the CLI."""

from __future__ import annotations

from typing import Any

from sldb.stores.documents.doc_hashes import doc_hashes


def serialize_document(doc: Any) -> dict[str, Any]:
    return {"id": doc.name, "model_name": doc.model_name, "path": str(doc.path), "version": doc_version(doc), "payload": doc.payload, "semantic_tags": doc.semantic_tags, "provenance": provenance(doc)}


def provenance(doc: Any) -> dict[str, Any]:
    """The document's `sldb` block as read from its file now, or the defaults (`declared: false`)."""
    from pathlib import Path

    from sldb.stores.documents.provenance_stamp import provenance_of
    from sldb.store.layout import project_root
    from sldb.store.source_read import guarded_text

    root = project_root(Path(doc.store_path))
    found = provenance_of(guarded_text(root, root / doc.path) or "")
    return {**found.model_dump(by_alias=True), "declared": found.declared}


def doc_version(doc: Any) -> str | None:
    """The document's field hash (`content_hash`): the version token a client echoes back on save.

    `content_hash` is a pure function of the extracted payload, so it matches the payload
    equality the optimistic lock in /save uses, and rotates on every field write. A document
    edited outside the API is re-indexed first (that one document only: one stat when its
    file did not move), so the version handed back is the one `apply_batch` contrasts
    `expected_version` against, not the stale shard's.
    """
    from pathlib import Path

    from sldb.stores.stale_refresh import refresh_one
    from sldb.store.layout import project_root

    store_path = Path(doc.store_path)
    refresh_one(store_path, project_root(store_path), doc.model_name, doc.name)
    return doc_hashes(store_path, doc.model_name, doc.name)[1]