"""Staged tracked documents the store index has not hashed: the fingerprint of a hand edit the
pre-commit hook refuses (`install_init_hook`)."""

from __future__ import annotations

from pathlib import Path
from sldb.api.stores.indexed_documents import indexed_entries
from sldb.ports.git import run_git, toplevel
from sldb.store.hashing import hash_text
from sldb.api.stores.init_hook import relative_store


def _tracked_hashes(store_path: Path, top: Path) -> dict[str, str] | None:
    """`{path from toplevel: source_hash}` of the indexed documents; None without a readable index."""
    # Document paths are relative to the project root (the store's parent), staged ones to toplevel.
    root_rel = relative_store(store_path.parent, top)
    prefix = "" if root_rel in (None, ".", "") else f"{root_rel}/"
    try:
        return {f"{prefix}{e['path']}": e["source_hash"] for e in indexed_entries(store_path)}
    except Exception:  # noqa: BLE001 - fail open: no index, nothing to compare against
        return None


def staged_hand_edits(store_path: Path) -> list[str]:
    """Staged tracked documents whose staged content the store index has not hashed.

    That is the fingerprint of a hand edit: the file moved, `source_hash` did not. A deletion
    still listed in the index has the same shape (a removal through sldb takes the entry with
    it). Without a readable local index there is nothing to compare against, and the check
    passes nothing on — fail open rather than lock anyone out of their own repository.
    """
    store_path = Path(store_path)
    top = toplevel(store_path)
    tracked = _tracked_hashes(store_path, top) if top is not None and relative_store(store_path, top) is not None else None
    if not tracked:
        return []
    return [path for status, path in _staged(top) if path in tracked and _moved(top, status, path, tracked[path])]


def hand_edit_message(paths: list[str]) -> str:
    """The refusal: one line per document, naming the sldb commands that make the change instead."""
    return "\n".join(
        f"sldb: {path} is tracked by this store but was changed without sldb; redo the change through "
        "sldb (`sldb docs replace`, `sldb docs update` or `sldb fields save`), or reindex it with "
        "`sldb stores update`, and stage it together with the updated .sldb/ index"
        for path in paths
    )


def _staged(top: Path) -> list[tuple[str, str]]:
    """(status letter, path) of every staged change; a rename/copy reports its destination."""
    done = run_git("diff", "--cached", "--name-status", "-z", "--diff-filter=ACMDR", cwd=top, text=False)
    if done.returncode != 0:
        return []
    return _name_status_pairs([t.decode("utf-8", "surrogateescape") for t in done.stdout.split(b"\0") if t])


def _name_status_pairs(tokens: list[str]) -> list[tuple[str, str]]:
    """`(status, path)` from `--name-status -z` tokens; a rename/copy keeps its destination."""
    staged, i = [], 0
    while i < len(tokens):
        status, i = tokens[i][0], i + 1
        if status in "RC" and i + 1 < len(tokens):
            i += 1  # the origin path: the destination is the one being committed
        if i < len(tokens):
            staged.append((status, tokens[i]))
            i += 1
    return staged


def _moved(top: Path, status: str, path: str, source_hash: str) -> bool:
    if status == "D":
        return True
    done = run_git("show", f":{path}", cwd=top, text=False)
    if done.returncode != 0:
        return False
    try:
        text = done.stdout.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return hash_text(text.replace("\r\n", "\n").replace("\r", "\n")) != source_hash
