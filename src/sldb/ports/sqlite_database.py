"""One connection to one SQLite file with a re-entrant transaction (`sldb.ports.sqlite`)."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterable, Iterator


_BUSY_TIMEOUT_MS = 30_000


class Database:
    """One connection to one file, with a re-entrant transaction."""

    def __init__(self, path: Path, schema: str) -> None:
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(path), isolation_level=None, timeout=_BUSY_TIMEOUT_MS / 1000)
        self._conn.execute(f"PRAGMA busy_timeout={_BUSY_TIMEOUT_MS}")
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA synchronous=NORMAL")
        self._conn.executescript(schema)
        self.depth = 0
        self.inode = inode(path)
        self.on_rollback: list = []

    @contextmanager
    def transaction(self) -> Iterator["Database"]:
        """One transaction for the outermost block; nested blocks join it."""
        if self.depth:
            yield from self._joined()
            return
        self._begin()
        try:
            yield self
        except BaseException:
            self._rollback()
            raise
        self._commit()

    def _joined(self) -> Iterator["Database"]:
        self.depth += 1
        try:
            yield self
        finally:
            self.depth -= 1

    def _begin(self) -> None:
        self._conn.execute("BEGIN IMMEDIATE")
        self.depth = 1

    def _rollback(self) -> None:
        """Undo the transaction, then run what was registered to forget its effects."""
        self.depth = 0
        self._conn.execute("ROLLBACK")
        callbacks, self.on_rollback = self.on_rollback, []
        for callback in callbacks:
            callback()

    def _commit(self) -> None:
        self.depth = 0
        self.on_rollback = []
        self._conn.execute("COMMIT")

    @property
    def in_transaction(self) -> bool:
        return self.depth > 0

    def rows(self, sql: str, params: Iterable[Any] = ()) -> list[tuple]:
        return self._conn.execute(sql, tuple(params)).fetchall()

    def one(self, sql: str, params: Iterable[Any] = ()) -> tuple | None:
        return self._conn.execute(sql, tuple(params)).fetchone()

    def write(self, sql: str, params: Iterable[Any] = ()) -> None:
        with self.transaction():
            self._conn.execute(sql, tuple(params))

    def write_many(self, sql: str, seq: Iterable[Iterable[Any]]) -> None:
        with self.transaction():
            self._conn.executemany(sql, [tuple(p) for p in seq])

    def close(self) -> None:
        self._conn.close()



def inode(path: Path) -> int | None:
    """The file's inode, None when it is gone: a file replaced under an open connection."""
    try:
        return path.stat().st_ino
    except OSError:
        return None
