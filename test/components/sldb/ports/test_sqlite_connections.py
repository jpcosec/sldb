"""The bounded connection cache of `sldb.ports.sqlite`: opening many databases (one per
store) must not hold their descriptors for the life of the process."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from sldb.ports import sqlite_connections
from sldb.ports.sqlite import database

MAX_CONNECTIONS = getattr(sqlite_connections, "MAX_CONNECTIONS", 16)

SCHEMA = "CREATE TABLE IF NOT EXISTS t (x INTEGER PRIMARY KEY);"
FD_DIR = Path("/proc/self/fd")


def _open_db(tmp_path: Path, name: str):
    return database(tmp_path / f"{name}.sqlite", SCHEMA)


def _descriptors_of(paths: list[Path]) -> int:
    if not FD_DIR.is_dir():
        return 0
    wanted = {str(p.resolve()) for p in paths}
    count = 0
    for fd in FD_DIR.iterdir():
        try:
            target = os.readlink(fd)
        except OSError:
            continue
        if any(target == w or target.startswith(w + "-") for w in wanted):
            count += 1
    return count


def test_opening_more_databases_than_the_cap_closes_the_evicted(tmp_path):
    paths = [tmp_path / f"db{i}.sqlite" for i in range(MAX_CONNECTIONS * 3)]
    for path in paths:
        database(path, SCHEMA).write("INSERT INTO t VALUES (1)")
    # Each open connection holds index + WAL + SHM; evicted ones hold none.
    assert _descriptors_of(paths) <= MAX_CONNECTIONS * 3


def test_an_evicted_database_reopens_on_next_use(tmp_path):
    first = _open_db(tmp_path, "first")
    first.write("INSERT INTO t VALUES (7)")
    for i in range(MAX_CONNECTIONS * 2):
        _open_db(tmp_path, f"other{i}")
    assert first.one("SELECT x FROM t") == (7,)


def test_a_database_in_transaction_is_not_evicted(tmp_path):
    held = _open_db(tmp_path, "held")
    with held.transaction():
        for i in range(MAX_CONNECTIONS * 2):
            _open_db(tmp_path, f"other{i}")
        held.write("INSERT INTO t VALUES (3)")
    assert held.one("SELECT x FROM t") == (3,)


@pytest.mark.skipif(not FD_DIR.is_dir(), reason="descriptor counting needs /proc/self/fd")
def test_opening_many_stores_keeps_descriptors_bounded(tmp_path):
    from sldb.api import init_store, read_store

    def total_fds() -> int:
        return len(list(FD_DIR.iterdir()))

    first = tmp_path / "s0"
    first.mkdir()
    read_store(init_store(first).store_path)
    baseline = total_fds()
    for i in range(1, 30):
        root = tmp_path / f"s{i}"
        root.mkdir()
        read_store(init_store(root).store_path)
    # Without the bound this grows by ~3 per store; with it, at most the cap's descriptors.
    assert total_fds() - baseline <= MAX_CONNECTIONS * 3


def test_opening_an_existing_index_does_not_wait_for_its_writer(tmp_path, monkeypatch):
    """The schema's `INSERT OR IGNORE` took the write lock on every open: a reader of a linked
    store waited the whole busy timeout behind that store's writer ("database is locked")."""
    import sqlite3
    from sldb.ports import sqlite_connection as sc

    schema = "CREATE TABLE IF NOT EXISTS meta(k PRIMARY KEY, v); INSERT OR IGNORE INTO meta VALUES ('schema', '1');"
    path = tmp_path / "index.sqlite"
    sc.open_index_connection(path, schema).close()
    writer = sqlite3.connect(str(path), isolation_level=None)
    writer.execute("BEGIN IMMEDIATE")
    monkeypatch.setattr(sc, "BUSY_TIMEOUT_MS", 200)
    try:
        reader = sc.open_index_connection(path, schema)
        assert reader.execute("SELECT v FROM meta").fetchall() == [("1",)]
    finally:
        writer.execute("ROLLBACK")
    changed = schema + " CREATE TABLE IF NOT EXISTS extra(x);"
    assert sc.open_index_connection(path, changed).execute("SELECT name FROM sqlite_master WHERE name='extra'").fetchall() == [("extra",)]
