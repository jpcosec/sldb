"""One document's section hashes and root in the SQLite index (its Merkle level)."""

from __future__ import annotations

from pathlib import Path

from sldb.store.io.index_db import db_of


def set_sections(store_path: Path, model: str, name: str, root_hash: str, sections: list[tuple[str, str]]) -> None:
    """Replace one document's section hashes and its root: the only rows its write touches."""
    db, scope = db_of(store_path, create=True), Path(store_path).name
    with db.transaction():
        db.write("DELETE FROM sections_hash WHERE scope=? AND model=? AND name=?", (scope, model, name))
        db.write_many("INSERT INTO sections_hash VALUES (?,?,?,?,?,?)", [(scope, model, name, i, h, d) for i, (h, d) in enumerate(sections)])
        db.write("UPDATE documents SET root_hash=? WHERE scope=? AND model=? AND name=?", (root_hash, scope, model, name))


def document_root(store_path: Path, model: str, name: str) -> str | None:
    """The document's hash over its sections (`sldb.store.section_merkle`); '' before its sections are indexed."""
    row = db_of(store_path).one("SELECT root_hash FROM documents WHERE scope=? AND model=? AND name=?", (Path(store_path).name, model, name))
    return None if row is None else row[0]


def section_hashes(store_path: Path, model: str, name: str) -> list[tuple[str, str]]:
    rows = db_of(store_path).rows("SELECT heading, hash FROM sections_hash WHERE scope=? AND model=? AND name=? ORDER BY ord",
                                  (Path(store_path).name, model, name))
    return [(h, d) for h, d in rows]
