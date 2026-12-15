"""A Markdown file edited behind sldb's back is re-indexed on the next read of its store.

Each document row keeps the mtime/size it was hashed from. `refresh_stale` stats every tracked file (no read); a moved stat is read and hashed — same text only records the stat in `.sldb_cache/` (a read never rewrites `.sldb/` for an mtime-only change), otherwise the document is rehashed under the store lock, unless declared policy or a raw source leaves it stale for `stores check`. `refresh_one` does the same for one document. `open_store` calls `refresh_on_open` once per operation; a lock held elsewhere, or nested inside a write, skips the refresh.
"""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from sldb.api.stores.stale_scan import document_is_stale, stale_documents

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


def refresh_one(store_path: Path, root: Path, model: str, name: str, pythonpath: str | None = None) -> bool:
    """Re-index one hand-edited document if policy absorbs it (`refresh_stale`'s rules, one document): True when re-indexed; one stat when nothing moved."""
    if _refresh_blocked(store_path) or not document_is_stale(store_path, root, model, name):
        return False
    stale = _absorbable(store_path, {model: [name]}, pythonpath)
    return bool(stale) and _reindex(store_path, root, stale, pythonpath)


def _refresh_blocked(store_path: Path) -> bool:
    """Whether a read must not re-index now: trusted chain, index being built, or a write lock this process holds."""
    from sldb.api.stores.index_build import _BUILDING
    from sldb.store.io.lock import _HELD
    from sldb.store.runtime_cache_signature import trust_chain

    return trust_chain() or _BUILDING or bool(_HELD.get(str(Path(store_path).resolve())))


def _reindex(store_path: Path, root: Path, stale: dict[str, list[str]], pythonpath: str | None) -> bool:
    from sldb.api.stores.update_store_indexes import refresh_documents
    from sldb.store.exceptions import SLDBStoreError

    try:
        refresh_documents(store_path, root, stale, pythonpath)
    except SLDBStoreError:
        return False
    return True


#: What a store's declared policy may answer to a hand edit for a read to absorb it; `error`
#: and `hook:` leave the document stale for `stores check` to judge.
_ABSORBED = frozenset({"alert", "allow", "ignore", "reindex"})


def _absorbable(store_path: Path, stale: dict[str, list[str]], pythonpath: str | None) -> dict[str, list[str]]:
    """Stale documents a read re-indexes: those the declared policy lets through, or, with nothing declared, any but a raw source (`authority: source_raw`). A read absorbs a hand edit all the same (2026-12-07: editing Markdown by hand needs no update command), even though sldb's default calls a hand edit of a `generated` document an error."""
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
    """`refresh_stale` as `open_store` runs it: a stat per tracked file, never inside a write this process holds, never while the index is being built."""
    if _refresh_blocked(store_path):
        return
    stack = _SESSION_CHECKED.get(str(Path(store_path).resolve()))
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
