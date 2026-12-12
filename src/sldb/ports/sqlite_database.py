"""One connection to one SQLite file with a re-entrant transaction (`sldb.ports.sqlite`)."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterable, Iterator


_BUSY_TIMEOUT_MS = 30_000


def _ensure_wal(conn: sqlite3.Connection) -> None:
    """WAL is a property of the file, kept once set: only switch when it is not WAL yet. The switch
    needs the file to itself and SQLite does not always wait for it, so while another process
    is creating the same index it is retried for as long as the busy timeout."""
    import time

    deadline = time.monotonic() + _BUSY_TIMEOUT_MS / 1000
    while True:
        try:
            if conn.execute("PRAGMA journal_mode").fetchone()[0].lower() != "wal":
                conn.execute("PRAGMA journal_mode=WAL")
            return
        except sqlite3.OperationalError as exc:
            if "locked" not in str(exc) or time.monotonic() > deadline:
                raise
            time.sleep(0.02)


class Database:
    """One connection to one file, with a re-entrant transaction."""

    def __init__(self, path: Path, schema: str) -> None:
        self.path = path
        if not path.parent.is_dir():  # opening an existing index (a read) must not touch the disk
            path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(path), isolation_level=None, timeout=_BUSY_TIMEOUT_MS / 1000)
        self._conn.execute(f"PRAGMA busy_timeout={_BUSY_TIMEOUT_MS}")
        _ensure_wal(self._conn)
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
