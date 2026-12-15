"""Ejecución SPARQL 1.1 de solo lectura sobre un `Store` de Oxigraph."""

from __future__ import annotations

from typing import Any

from sldb.store.graph.backend.lazy_oxigraph import pyoxigraph
from sldb.store.graph.backend.sparql_decode import decode_term, leading_verb

_UPDATE_VERBS = frozenset({"INSERT", "DELETE", "LOAD", "CLEAR", "CREATE", "DROP", "COPY", "MOVE", "ADD"})


def _collect_rows(ox: Any, solutions: Any, limit: int | None) -> tuple[list[dict[str, Any]], bool]:
    rows: list[dict[str, Any]] = []
    truncated = False
    for row in solutions:
        if limit is not None and len(rows) >= limit:
            truncated = True
            break
        rows.append({v.value: decode_term(ox, row[v]) for v in solutions.variables if row[v] is not None})
    return rows, truncated


def _select_result(ox: Any, solutions: Any, limit: int | None) -> dict[str, Any]:
    variables = [v.value for v in solutions.variables]
    rows, truncated = _collect_rows(ox, solutions, limit)
    out: dict[str, Any] = {"form": "select", "vars": variables, "rows": rows}
    if limit is not None:
        out["truncated"] = truncated
    return out


def _triples_result(ox: Any, result: Any, verb: str) -> dict[str, Any]:
    lines = sorted({f"{t.subject} {t.predicate} {t.object} ." for t in result})
    return {"form": "describe" if verb == "DESCRIBE" else "construct", "triples": ("\n".join(lines) + "\n") if lines else ""}


def _result_of(ox: Any, result: Any, verb: str, limit: int | None) -> dict[str, Any]:
    if isinstance(result, ox.QuerySolutions):
        return _select_result(ox, result, limit)
    if isinstance(result, ox.QueryBoolean):
        return {"form": "ask", "boolean": bool(result)}
    if isinstance(result, ox.QueryTriples):
        return _triples_result(ox, result, verb)
    raise TypeError(f"Unexpected pyoxigraph query result: {type(result).__name__}")


def run_sparql(store: Any, query: str, *, limit: int | None = None, use_default_graph_as_union: bool = True) -> dict[str, Any]:
    """Ejecuta una consulta SPARQL 1.1 de solo lectura contra el store proyectado."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("SPARQL query must be a non-blank string")
    if limit is not None and limit <= 0:
        raise ValueError(f"limit must be positive, got {limit!r}")
    verb = leading_verb(query)
    if verb in _UPDATE_VERBS:
        raise ValueError(f"SPARQL update ({verb}) is forbidden in read-only mode")
    ox = pyoxigraph()
    result = store.query(query, use_default_graph_as_union=use_default_graph_as_union)
    return _result_of(ox, result, verb, limit)
