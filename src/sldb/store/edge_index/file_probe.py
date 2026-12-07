"""`source_read.unreadable_reason` and `source_stat` for every tracked file of one root at one
`lstat` per file (`live_stale` checks them all on each read of the edge index).

A regular file resolves to its directory's real path plus its own name, so each directory is
resolved once per check instead of every file's whole path (a `realpath` is one `lstat` per
component): the same verdicts, a fraction of the system calls.
"""

from __future__ import annotations

import os
import stat
from pathlib import Path


class FileProbe:
    def __init__(self, root: Path):
        self.base = os.path.join(str(root), "")
        self.real_root = os.path.join(os.path.realpath(root), "")
        self.dirs: dict[str, bool] = {}

    def state(self, rel: str) -> tuple[Path, list[int] | None, bool]:
        """(path, `[mtime_ns, size]` or None when missing, whether it must not be read: a
        symlink, or a path that resolves outside the root)."""
        path = os.path.join(self.base, rel)  # an absolute rel stays itself, as `root / rel` does
        try:
            st = os.lstat(path)
        except OSError:
            return Path(path), None, False
        unreadable = stat.S_ISLNK(st.st_mode) or not self._inside(os.path.dirname(path))
        return Path(path), [st.st_mtime_ns, st.st_size], unreadable

    def _inside(self, directory: str) -> bool:
        hit = self.dirs.get(directory)
        if hit is None:
            hit = self.dirs[directory] = os.path.join(os.path.realpath(directory), "").startswith(self.real_root)
        return hit
