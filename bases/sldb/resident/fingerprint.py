"""The state on disk of the code a resident runs, so it never serves code that changed.

Two parts: every file under the watched package directories (sources and packaged data, new
files included; `__pycache__` left out), and the source file of every other loaded module
outside the standard library (site-packages, a model package a store imports). Both are
(mtime_ns, size) per path: a few milliseconds of `stat` for a couple of thousand files.
"""

from __future__ import annotations

import os
import sys
import sysconfig

_STDLIB = tuple(os.path.realpath(sysconfig.get_paths()[k]) + os.sep for k in ("stdlib", "platstdlib"))


def take(watch: list[str], known: dict[str, tuple[int, int]] | None = None) -> dict[str, tuple[int, int]]:
    """{path: (mtime_ns, size)} of the watched trees and the loaded modules' files. With
    `known` (a previous fingerprint), a module file first seen now is added with its state."""
    found: dict[str, tuple[int, int]] = {}
    for root in watch:
        for directory, subdirs, files in os.walk(root):
            subdirs[:] = [d for d in subdirs if d != "__pycache__"]
            for name in files:
                _add(found, os.path.join(directory, name))
    for path in _module_files():
        if path not in found:
            _add(found, path)
    return found


def changed(before: dict[str, tuple[int, int]], watch: list[str]) -> bool:
    """Whether any file of `before` moved or vanished, or a watched tree gained a file. A
    module loaded since `before` was taken is folded into it (its code is what is running)."""
    now = take(watch)
    for path, state in now.items():
        if path not in before:
            if _under(path, watch):
                return True
            before[path] = state
        elif before[path] != state:
            return True
    return any(path not in now for path in before)


def _module_files() -> list[str]:
    paths = []
    for module in list(sys.modules.values()):
        path = getattr(module, "__file__", None)
        if path and os.path.isabs(path) and not path.startswith(_STDLIB):
            paths.append(path)
    return paths


def _under(path: str, roots: list[str]) -> bool:
    return any(path.startswith(os.path.join(root, "")) for root in roots)


def _add(found: dict[str, tuple[int, int]], path: str) -> None:
    try:
        st = os.stat(path)
    except OSError:
        return
    found[path] = (st.st_mtime_ns, st.st_size)
