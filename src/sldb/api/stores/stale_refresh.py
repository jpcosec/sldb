"""A Markdown file edited behind sldb's back is re-indexed on the next read of its store.

Each document row of the SQLite index keeps the mtime and size of the file it was hashed from.
`refresh_stale` stats every tracked file (no read): a file whose stat matches is current. One
whose stat moved is read and hashed; if the text is the same only the stat is recorded — in
`.sldb_cache/`, so a read never rewrites `.sldb/` for an mtime-only change (a fresh clone) —
otherwise the document is rehashed and the derived indexes catch up, under the store lock, in
one transaction, unless the store's declared policy says a hand edit of that document is an
error or runs a hook, or the document is a raw source: then it stays stale for `stores check`. `open_store` calls it once per operation; a store whose lock another process
holds is left for that writer, and a nested call inside a write is skipped.
"""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from sldb.api.stores.stale_scan import stale_documents

_SESSION_CHECKED: dict[str, list[bool]] = {}


@contextmanager
def stale_checked_once(store_path: str | Path) -> Iterator[None]:
    """Ensure `refresh_on_open` scans mtimes at most once for `store_path` inside the block."""
    key = str(Path(store_path).resolve())
    stack = _SESSION_CHECKED.setdefault(key, [])
    stack.append(False)
    try:
        yield
    finally:
        stack.pop()
        if not stack:
            _SESSION_CHECKED.pop(key, None)


def refresh_stale(store_path: Path, root: Path, pythonpath: str | None = None) -> list[str]:
    """Re-index the documents edited behind sldb's back; their names, `Model/name`."""
    from sldb.api.stores.update_store_indexes import refresh_documents
    from sldb.store.exceptions import SLDBStoreError

    stale = _absorbable(store_path, stale_documents(store_path, root), pythonpath)
    try:
        if stale:
            refresh_documents(store_path, root, stale, pythonpath)
    except SLDBStoreError:
        return []  # another process holds the lock: it is writing, and will see the file itself
    return [f"{model}/{name}" for model, names in sorted(stale.items()) for name in names]


#: What a store's declared policy may answer to a hand edit for a read to absorb it; `error`
#: and `hook:` leave the document stale for `stores check` to judge.
_ABSORBED = frozenset({"alert", "allow", "ignore", "reindex"})


def _absorbable(store_path: Path, stale: dict[str, list[str]], pythonpath: str | None) -> dict[str, list[str]]:
    """The stale documents a read re-indexes: those whose hand edit the store's declared policy
    lets through, or, with nothing declared, any but a raw source (`authority: source_raw`).
    sldb's default reads a hand edit of a `generated` document as an error; a read absorbs it
    all the same (2026-12-07: editing a Markdown file by hand needs no update command)."""
    if not stale:
        return stale
    from sldb.api.stores.judge_findings import SubjectIndex
    from sldb.api.stores.policy import Policy

    policy, subjects = Policy.of_store(store_path), SubjectIndex(store_path, pythonpath)
    kept = {m: [n for n in names if _absorbed(policy, subjects, m, n)] for m, names in stale.items()}
    return {m: names for m, names in kept.items() if names}


def _absorbed(policy, subjects, model: str, name: str) -> bool:
    declared = next((policy.declared[s]["data-mutation"] for s in (model, "*") if "data-mutation" in policy.declared.get(s, {})), None)
    return declared in _ABSORBED if declared is not None else subjects.subject(model, name).authority != "source_raw"


def refresh_on_open(store_path: Path, root: Path) -> None:
    """`refresh_stale` as `open_store` runs it: a stat per tracked file, never inside a write
    this process holds, never while the index is being built."""
    from sldb.api.stores.index_build import _BUILDING
    from sldb.store.io.lock import _HELD
    from sldb.store.runtime_cache_signature import trust_chain

    key = str(Path(store_path).resolve())
    if trust_chain() or _BUILDING or _HELD.get(key):
        return
    stack = _SESSION_CHECKED.get(key)
    if stack is not None:
        if stack[-1]:
            return
        stack[-1] = True
    refresh_stale(store_path, root)


def _register() -> None:
    from sldb.api.stores.index_build import ensure_index
    from sldb.api.stores.open_store import AFTER_OPEN, BEFORE_OPEN

    if ensure_index not in BEFORE_OPEN:
        BEFORE_OPEN.append(ensure_index)
    if refresh_on_open not in AFTER_OPEN:
        AFTER_OPEN.append(refresh_on_open)


_register()
