"""Which tracked documents a hand edit moved since the SQLite index hashed them
(`sldb.api.stores.stale_refresh` re-indexes them)."""

from __future__ import annotations

import os
from collections.abc import Iterable
from pathlib import Path

from sldb.store.hashing import hash_text
from sldb.store.io import index_documents
from sldb.store.source_read import read_source_text, unreadable_reason


def stale_documents(store_path: Path, root: Path) -> dict[str, list[str]]:
    """{model: [names]} of tracked documents whose text moved since they were indexed. Only
    `lstat` runs for a file whose state matches; a symlink, a path that escapes the root or a
    missing file is never opened here (`stores check` names it). A file touched but with the
    same text gets its new stat recorded, taken before the read — in `.sldb_cache/`, never in
    the index: a read must not rewrite `.sldb/` for a change that is only the mtime (a fresh
    clone), and the cached stat (keyed by the hash it was verified against) is what the next
    read compares against instead of rehashing."""
    base = os.path.join(str(root), "")
    cached = index_documents.cached_file_states(store_path)
    found = [(m, n, Path(base + rel), h, st) for m, n, rel, h, t, z in index_documents.document_states(store_path)
             if (st := _stat_moved(base + rel, (t, z))) is not None and cached.get((m, n)) != (*st, h)]
    checked = [(m, n, h, st, _same_text(path, h)) for m, n, path, h, st in found if unreadable_reason(root, path) is None]
    if same := [(m, n, *st, h) for m, n, h, st, ok in checked if ok]:
        index_documents.record_cached_file_states(store_path, same)
    return _by_model((model, name) for model, name, _h, _st, ok in checked if not ok)


def document_is_stale(store_path: Path, root: Path, model: str, name: str) -> bool:
    """Whether one tracked document's text moved since it was indexed: the `stale_documents`
    verdict for a single document, with one stat (and, only when it moved and no cached stat
    covers it, one read) instead of sweeping the store."""
    found = _moved_document(store_path, root, model, name)
    if found is None or unreadable_reason(root, found[0]) is not None:
        return False
    path, source_hash, stat = found
    if _same_text(path, source_hash):
        index_documents.record_cached_file_states(store_path, [(model, name, *stat, source_hash)])
        return False
    return True


def _moved_document(store_path: Path, root: Path, model: str, name: str) -> tuple[Path, str, tuple[int, int]] | None:
    """(path, source_hash, stat) when the file's stat moved beyond the recorded and cached
    ones, else None (untracked, stat matches, or a cached stat already verified this text)."""
    state = index_documents.document_state(store_path, model, name)
    if state is None:
        return None
    rel, source_hash, mtime_ns, size = state
    base = os.path.join(str(root), "")
    stat = _stat_moved(base + rel, (mtime_ns, size))
    if stat is None or index_documents.cached_file_states(store_path).get((model, name)) == (*stat, source_hash):
        return None
    return Path(base + rel), source_hash, stat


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


def _by_model(pairs: Iterable[tuple[str, str]]) -> dict[str, list[str]]:
    """`{model: [names]}` of `(model, name)` pairs, in order."""
    grouped: dict[str, list[str]] = {}
    for model, name in pairs:
        grouped.setdefault(model, []).append(name)
    return grouped
