"""Which tracked documents a hand edit moved since the SQLite index hashed them
(`sldb.api.stores.stale_refresh` re-indexes them)."""

from __future__ import annotations

import os
from pathlib import Path

from sldb.store.hashing import hash_text
from sldb.store.io import index_documents
from sldb.store.source_read import read_source_text, unreadable_reason


def stale_documents(store_path: Path, root: Path) -> dict[str, list[str]]:
    """{model: [names]} of tracked documents whose text moved since they were indexed. Only
    `lstat` runs for a file whose state matches; a symlink, a path that escapes the root or a
    missing file is never opened here (`stores check` names it). A file touched but with the
    same text gets its new stat recorded, taken before the read."""
    base = os.path.join(str(root), "")
    found = [(m, n, Path(base + rel), h, st) for m, n, rel, h, t, z in index_documents.document_states(store_path) if (st := _stat_moved(base + rel, (t, z))) is not None]
    checked = [(m, n, st, _same_text(path, h)) for m, n, path, h, st in found if unreadable_reason(root, path) is None]
    if same := [(m, n, *st) for m, n, st, ok in checked if ok]:
        index_documents.set_file_states(store_path, same)
    stale: dict[str, list[str]] = {}
    for model, name, _st, ok in checked:
        if not ok:
            stale.setdefault(model, []).append(name)
    return stale


def _stat_moved(path: str, recorded: tuple[int, int]) -> tuple[int, int] | None:
    """The file's (mtime_ns, size) when it differs from the recorded one; None when it matches
    or the path is gone. One `lstat` on a string: this runs for every tracked file on each read."""
    try:
        st = os.lstat(path)
    except OSError:
        return None
    now = (st.st_mtime_ns, st.st_size)
    return None if now == recorded else now


def _same_text(path: Path, source_hash: str) -> bool:
    try:
        return bool(source_hash) and hash_text(read_source_text(path)) == source_hash
    except (OSError, UnicodeDecodeError):
        return True  # unreadable here: left to `stores check`, not re-indexed on a read
