"""The SQLite index of one store as a whole: built or not, present or not, dropped."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from sldb.core.command_scope import memo, remembered
from sldb.store.io.index_schema import SCHEMA_VERSION, db_of, db_path_of, next_rev


def is_built(store_path: Path) -> bool:
    """Built from the sources once; False without a database (and none is created to say so)."""
    if not db_path_of(store_path).is_file():
        return False
    row = db_of(store_path).one("SELECT value FROM meta WHERE key=?", (f"built:{Path(store_path).name}",))
    return row is not None


def mark_built(store_path: Path) -> None:
    db_of(store_path, create=True).write("INSERT OR REPLACE INTO meta VALUES (?, ?)", (f"built:{Path(store_path).name}", SCHEMA_VERSION))


def has_store(store_path: Path) -> bool:
    """Whether the index holds a store root for this store (`store_exists`, without a file).
    Inside a command scope (`sldb.core.command_scope`) a store found once is not asked again."""
    return remembered("has_store", str(store_path), lambda: _has_store(store_path), keep=bool)


def _has_store(store_path: Path) -> bool:
    path = db_path_of(store_path)
    if not path.is_file() or not Path(store_path).is_dir():
        return False
    row = db_of(store_path).one("SELECT 1 FROM records WHERE scope=? AND kind='store_index'", (Path(store_path).name,))
    return row is not None


def drop_store(store_path: Path) -> None:
    """Every row of this store (core) — the cache rows shared by the project root stay."""
    db, scope = db_of(store_path, create=True), Path(store_path).name
    (memo("has_store") or {}).pop(str(store_path), None)
    with db.transaction():
        next_rev(db)
        db.write("UPDATE meta SET value = lower(hex(randomblob(8))) WHERE key = 'identity'")
        db.write("DELETE FROM documents WHERE scope=?", (scope,))
        db.write("DELETE FROM sections_hash WHERE scope=?", (scope,))
        db.write("DELETE FROM records WHERE scope=?", (scope,))
        db.write("DELETE FROM meta WHERE key=?", (f"built:{scope}",))


def drop_cache_kinds(store_path: Path, kinds: Iterable[str]) -> None:
    db = db_of(store_path, create=True)
    with db.transaction():
        next_rev(db)
        for kind in kinds:
            db.write("DELETE FROM records WHERE scope='' AND kind=?", (kind,))
