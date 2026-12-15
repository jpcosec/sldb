"""The section level of the store's Merkle tree: a document's hash over its sections.

`section_hashes` cuts a document's text at the spans its sections index records and hashes
each piece; the document's `root_hash` is the hash of its head (what comes before the first
section: the frontmatter and the title) and of every (section path, hash) in order. A write
rehashes only the document it changed: its sections, its root, then its model's roster and
the store root (`sldb.store.ops.cascade_store_hash`), all from rows of the index, never from
another document's file.
"""

from __future__ import annotations

from sldb.store.hashing import hash_payload, hash_text


def section_hashes(text: str, sections) -> tuple[str, list[tuple[str, str]]]:
    """(root_hash, [(section path, hash)]) of a document whose sections index is `sections`."""
    lines = text.splitlines(keepends=True)
    starts = [s.line_start for s in sections if s.line_start]
    head_end = (min(starts) - 1) if starts else len(lines)
    pieces = [(s.path, hash_text("".join(lines[s.line_start - 1:s.line_end or len(lines)]) if s.line_start else s.title)) for s in sections]
    return hash_payload({"head": hash_text("".join(lines[:head_end])), "sections": pieces}), pieces


def record_sections(store_path, model: str, name: str, text: str, sections) -> None:
    """Store one document's section hashes and root in the index."""
    from sldb.store.io import index_db
    from sldb.store.io import index_documents

    root_hash, pieces = section_hashes(text, sections)
    index_documents.set_sections(store_path, model, name, root_hash, pieces)
