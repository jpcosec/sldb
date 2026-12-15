"""La identidad del store de un residente: (device, inode) de su raíz y de su `.sldb`."""

from __future__ import annotations

import os


def identity_of(path: str) -> tuple[int, int] | None:
    """(device, inode) de `path`, o None si no existe: aparecer o desaparecer ya es otro store."""
    try:
        st = os.stat(path)
    except OSError:
        return None
    return (st.st_dev, st.st_ino)


def store_identity(root: str | None) -> tuple[tuple[int, int] | None, tuple[int, int] | None] | None:
    """(device, inode) of `root` and of its `.sldb`, or None when there is no root to watch.
    A missing directory is None: appearing or vanishing is itself a change of identity."""
    if not root:
        return None
    return (identity_of(os.path.join(root, "")), identity_of(os.path.join(root, ".sldb")))
