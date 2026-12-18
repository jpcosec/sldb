"""The runtime cache's answer to a write another process made (`sldb.store.io.foreign_writes`):
a new operation on that store, so the document rosters and the leaf sweep revalidate against
the disk instead of serving what this process loaded before."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from sldb.store import documents_hash
from sldb.store.io import index_db
from sldb.store.io.foreign_writes import foreign_since


def generation_seen(s_path: Path, new_operation: Callable[[Path], None]) -> int:
    """The index's generation now; when it carries someone else's write, a new operation first."""
    generation = index_db.generation(s_path)
    if foreign_since(str(index_db.db_path_of(s_path)), generation):
        new_operation(s_path)
        documents_hash.new_operation(s_path)
    return generation
