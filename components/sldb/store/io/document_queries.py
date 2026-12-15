"""Filtered `(model, name, path)` rows from SQLite using the `documents` keys."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from sldb.store.io.index_db import db_of, db_path_of


def query_rows(
    store_path: Path,
    *,
    models: Iterable[str] | None = None,
    path_prefix: str | None = None,
    name_prefix: str | None = None,
    exact_name: str | None = None,
    exact_path: str | None = None,
    name_or_path: str | None = None,
) -> list[tuple[str, str, str]]:
    """Filtered `(model, name, path)` rows from SQLite using `documents` keys and `documents_by_path`."""
    if not db_path_of(store_path).is_file():
        return []
    clauses, params = ["scope=?"], [Path(store_path).name]
    if _add_model_clause(models, clauses, params):
        return []
    _add_path_clause(path_prefix, exact_path, clauses, params)
    _add_name_clause(name_prefix, exact_name, name_or_path, clauses, params)
    sql = f"SELECT model, name, path FROM documents WHERE {' AND '.join(clauses)} ORDER BY path"
    return db_of(store_path).rows(sql, tuple(params))


def _add_model_clause(models: Iterable[str] | None, clauses: list, params: list) -> bool:
    """The `model IN (...)` clause; True when `models` is an empty selection (no rows at all)."""
    if models is None:
        return False
    model_list = list(models)
    if not model_list:
        return True
    clauses.append(f"model IN ({','.join('?' * len(model_list))})")
    params.extend(model_list)
    return False


def _add_path_clause(path_prefix: str | None, exact_path: str | None, clauses: list, params: list) -> None:
    """The exact-path clause, else the path-prefix range clause."""
    if exact_path is not None:
        clauses.append("path=?")
        params.append(exact_path)
    elif path_prefix:
        clauses.extend(["path>=?", "path<?"])
        params.extend([path_prefix, _prefix_upper(path_prefix)])


def _add_name_clause(name_prefix: str | None, exact_name: str | None, name_or_path: str | None, clauses: list, params: list) -> None:
    """The name-or-path clause, else the exact-name clause, else the name-prefix range."""
    if name_or_path is not None:
        clauses.append("(name=? OR path=?)")
        params.extend([name_or_path, name_or_path])
    elif exact_name is not None:
        clauses.append("name=?")
        params.append(exact_name)
    elif name_prefix:
        clauses.extend(["name>=?", "name<?"])
        params.extend([name_prefix, _prefix_upper(name_prefix)])


def _prefix_upper(prefix: str) -> str:
    return prefix[:-1] + chr(ord(prefix[-1]) + 1)


def document_entry_rows(store_path: Path) -> list[tuple[str, str, str, str, int, int]]:
    """`(model, name, path, source_hash, mtime_ns, size)` of every tracked document in one query."""
    if not db_path_of(store_path).is_file():
        return []
    sql = "SELECT model, name, path, source_hash, mtime_ns, size FROM documents WHERE scope=? ORDER BY model, name"
    return db_of(store_path).rows(sql, (Path(store_path).name,))
