"""Which documents `stores update` need not open: their file has the mtime and size the SQLite
index recorded when it hashed them (`sldb.store.io.index_documents`)."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def file_states(root: Path, documents_index: str, model: str) -> dict[str, tuple[int, int]]:
    """{name: (mtime_ns, size)} the index recorded for this model's files."""
    from sldb.store.io import index_documents

    store_path = (root / documents_index).parent.parent.parent
    return {name: (m, s) for mdl, name, _, _, m, s in index_documents.document_states(store_path) if mdl == model}


def unmoved(root: Path, doc: Any, state: tuple[int, int] | None, force: bool) -> bool:
    """The file has the mtime and size it was hashed at, and its hashes are complete: no read."""
    if force or state is None or state[1] < 0 or not doc.field_hashes or not doc.source_hash:
        return False
    try:
        st = (root / doc.path).lstat()
    except OSError:
        return False
    return (st.st_mtime_ns, st.st_size) == state
