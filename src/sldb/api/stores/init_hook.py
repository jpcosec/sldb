"""The pre-commit hook `sldb stores init` installs in a git repository: a commit is refused when a
document the store tracks was staged with content the store index has never hashed, which is how a
hand edit (an editor, Write/Edit) looks from git. A change made through sldb rehashes the document
into the index as it writes, so it passes; the remedy always goes through the sldb API.

Installed (and reinstalled, idempotently) by the CLI command `stores init`, never by the API
functions — the same split as the merge driver (`ensure_merge_driver`). A pre-existing foreign
`pre-commit` hook is preserved verbatim in `pre-commit.sldb-backup` next to it and run after the
sldb check passes, so installing this hook never silences someone else's.

The check itself is `sldb stores init-hook-check`, run by the hook script against the staged
blobs (`git show :<path>`), never the working tree: what is rejected is what would be committed.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

from sldb.api.stores.indexed_documents import indexed_entries
from sldb.ports.git import git_stdout, run_git, toplevel
from sldb.store.hashing import hash_text

MARKER = "# sldb-store-init-hook"
BACKUP_NAME = "pre-commit.sldb-backup"
FIX = "sldb stores init"


def ensure_init_hook(store_path: Path) -> Path | None:
    """Install (or reinstall) the pre-commit hook when `store_path` is in a git repo; never raises.

    Returns the hook path, or None outside git or when git failed (a warning goes to stderr then,
    the calling command goes on), mirroring `ensure_merge_driver`.
    """
    try:
        return install_init_hook(Path(store_path))
    except (RuntimeError, OSError, ValueError) as exc:
        sys.stderr.write(f"warning: could not install the sldb pre-commit hook ({exc}); run `{FIX}` again\n")
        return None


def install_init_hook(store_path: Path) -> Path | None:
    """Write `.git/hooks/pre-commit` (or `core.hooksPath`'s) for this store. None outside git,
    or when the store is not under the repository root."""
    top = toplevel(store_path)
    if top is None:
        return None
    rel = _relative(store_path, top)
    if rel is None:
        return None
    hooks = _hooks_dir(top)
    hooks.mkdir(parents=True, exist_ok=True)
    hook, backup = hooks / "pre-commit", hooks / BACKUP_NAME
    _preserve_foreign(hook, backup)
    hook.write_text(_script(rel), encoding="utf-8")
    hook.chmod(0o755)
    return hook


def staged_hand_edits(store_path: Path) -> list[str]:
    """Staged tracked documents whose staged content the store index has not hashed.

    That is the fingerprint of a hand edit: the file moved, `source_hash` did not. A deletion
    still listed in the index has the same shape (a removal through sldb takes the entry with
    it). Without a readable local index there is nothing to compare against, and the check
    passes nothing on — fail open rather than lock anyone out of their own repository.
    """
    store_path = Path(store_path)
    top = toplevel(store_path)
    rel = _relative(store_path, top) if top is not None else None
    if top is None or rel is None:
        return []
    # Document paths are relative to the project root (the store's parent), staged ones to toplevel.
    root_rel = _relative(store_path.parent, top)
    prefix = "" if root_rel in (None, ".", "") else f"{root_rel}/"
    try:
        tracked = {f"{prefix}{e['path']}": e["source_hash"] for e in indexed_entries(store_path)}
    except Exception:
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


def _script(rel_store: str) -> str:
    return (
        "#!/bin/sh\n"
        f"{MARKER}: installed by `sldb stores init`; reinstalls itself from there, and runs any hook\n"
        f"# that was here before it (kept in {BACKUP_NAME} beside this file) after the check.\n"
        f"# SLDB_NO_RESIDENT: check in process against the index on disk, never a resident's cached one.\n"
        f'if ! SLDB_NO_RESIDENT=1 sldb stores init-hook-check --store "{rel_store}"; then exit 1; fi\n'
        f'_sldb_backup="$(dirname "$0")/{BACKUP_NAME}"\n'
        'if [ -x "$_sldb_backup" ]; then exec "$_sldb_backup" "$@"; fi\n'
        "exit 0\n"
    )


def _preserve_foreign(hook: Path, backup: Path) -> None:
    """Keep a pre-existing hook that is not ours verbatim beside ours, to run after the check."""
    if hook.is_file() and MARKER not in hook.read_text(encoding="utf-8", errors="ignore"):
        shutil.copy2(hook, backup)


def _hooks_dir(top: Path) -> Path:
    configured = git_stdout(top, "config", "--get", "core.hooksPath", check=False).strip()
    if configured:
        path = Path(configured)
        return path if path.is_absolute() else top / path
    out = Path(git_stdout(top, "rev-parse", "--git-path", "hooks").strip())
    return out if out.is_absolute() else top / out


def _relative(store_path: Path, top: Path) -> str | None:
    try:
        return store_path.resolve().relative_to(top.resolve()).as_posix()
    except ValueError:
        return None


def _staged(top: Path) -> list[tuple[str, str]]:
    """(status letter, path) of every staged change; a rename/copy reports its destination."""
    done = run_git("diff", "--cached", "--name-status", "-z", "--diff-filter=ACMDR", cwd=top, text=False)
    if done.returncode != 0:
        return []
    tokens = [t.decode("utf-8", "surrogateescape") for t in done.stdout.split(b"\0") if t]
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
