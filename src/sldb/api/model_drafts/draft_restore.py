"""Snapshot the files a promotion rewrites, and put them back if the promotion fails.

Moved here from the CLI layer, which imports it from here.
"""

from __future__ import annotations

import contextlib
from collections.abc import Iterator
from pathlib import Path

from sldb.api.stores.open_store import open_store


def store_index_files(store: str | Path | None) -> list[Path]:
    """Every file a model reindex may rewrite besides the SQLite index (`restored_on_failure`
    rolls that back with its transaction): none today."""
    open_store(store)
    return []


@contextlib.contextmanager
def restored_on_failure(paths: list[Path], store: str | Path | None = None) -> Iterator[None]:
    """Snapshot ``paths``; if the block raises, write them back and re-raise. With `store`, the
    block is also one transaction of that store's index: a failure leaves no row behind."""
    snapshot = {p: p.read_bytes() if p.exists() else None for p in paths}
    try:
        with _index_transaction(store):
            yield
    except BaseException:
        _restore(snapshot)
        raise


def _restore(snapshot: dict[Path, bytes | None]) -> None:
    """Write every snapshotted file back, deleting the ones that did not exist."""
    for p, content in snapshot.items():
        if content is None:
            p.unlink(missing_ok=True)
        else:
            p.write_bytes(content)


@contextlib.contextmanager
def _index_transaction(store: str | Path | None) -> Iterator[None]:
    if store is None:
        yield
        return
    from sldb.store.io.lock import index_transaction

    with index_transaction(open_store(store).store_path):
        yield
