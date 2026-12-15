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

from sldb.ports.git import git_stdout, toplevel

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
    rel = relative_store(store_path, top) if top is not None else None
    if rel is None:
        return None
    return _write_hook(_hooks_dir(top), rel)


def _write_hook(hooks: Path, rel: str) -> Path:
    """Write the pre-commit hook into `hooks`, keeping a foreign hook that was there as the backup."""
    hooks.mkdir(parents=True, exist_ok=True)
    hook = hooks / "pre-commit"
    _preserve_foreign(hook, hooks / BACKUP_NAME)
    hook.write_text(_script(rel), encoding="utf-8")
    hook.chmod(0o755)
    return hook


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


def relative_store(store_path: Path, top: Path) -> str | None:
    try:
        return store_path.resolve().relative_to(top.resolve()).as_posix()
    except ValueError:
        return None


