"""Read-only SPARQL 1.1 execution over an Oxigraph `Store`."""

from __future__ import annotations

import re
from typing import Any

from sldb.store.graph.backend.lazy_oxigraph import pyoxigraph
from sldb.store.graph.backend.rdf_iris import XSD_NS

_UPDATE_VERBS = frozenset({"INSERT", "DELETE", "LOAD", "CLEAR", "CREATE", "DROP", "COPY", "MOVE", "ADD"})
_PROLOGUE_RE = re.compile(r"^\s*(?:BASE\s*<[^>]*>|PREFIX\s+[A-Za-z0-9_.\-]*:\s*<[^>]*>)\s*", re.IGNORECASE)


def _leading_verb(query: str) -> str:
    """Extract the leading SPARQL keyword after stripping comments and BASE/PREFIX prologue."""
    lines = [line for line in query.splitlines() if not line.lstrip().startswith("#")]
    rest = "\n".join(lines).lstrip()
    while rest:
        if rest.startswith("#"):
            nl = rest.find("\n")
            rest = "" if nl == -1 else rest[nl + 1 :].lstrip()
            continue
        match = _PROLOGUE_RE.match(rest)
        if not match:
            break
        rest = rest[match.end() :].lstrip()
    word = re.match(r"([A-Za-z]+)", rest)
    return word.group(1).upper() if word else ""


def _decode_term(ox: Any, term: Any) -> Any:
    if isinstance(term, ox.NamedNode):
        return term.value
    if isinstance(term, ox.BlankNode):
        return f"_:{term.value}"
    if isinstance(term, ox.Literal):
        if term.language is not None:
            return {"literal": term.value, "lang": term.language}
        dt = term.datatype.value if term.datatype is not None else ""
        if dt == f"{XSD_NS}integer":
            return int(term.value)
        if dt in (f"{XSD_NS}double", f"{XSD_NS}decimal", f"{XSD_NS}float"):
            return float(term.value)
        if dt == f"{XSD_NS}boolean":
            return term.value in ("true", "1")
        return term.value
    return str(term)


def run_sparql(
    store: Any,
    query: str,
    *,
    limit: int | None = None,
    use_default_graph_as_union: bool = True,
) -> dict[str, Any]:
    """Execute a read-only SPARQL 1.1 query against `store`."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("SPARQL query must be a non-blank string")
    if limit is not None and limit <= 0:
        raise ValueError(f"limit must be positive, got {limit!r}")
    verb = _leading_verb(query)
    if verb in _UPDATE_VERBS:
        raise ValueError(f"SPARQL update ({verb}) is forbidden in read-only mode")
    ox = pyoxigraph()
    result = store.query(query, use_default_graph_as_union=use_default_graph_as_union)
    if isinstance(result, ox.QuerySolutions):
        return _select_result(ox, result, limit)
    if isinstance(result, ox.QueryBoolean):
        return {"form": "ask", "boolean": bool(result)}
    if isinstance(result, ox.QueryTriples):
        lines = sorted({f"{t.subject} {t.predicate} {t.object} ." for t in result})
        return {"form": "describe" if verb == "DESCRIBE" else "construct", "triples": ("\n".join(lines) + "\n") if lines else ""}
    raise TypeError(f"Unexpected pyoxigraph query result: {type(result).__name__}")


def _select_result(ox: Any, solutions: Any, limit: int | None) -> dict[str, Any]:
    variables = [v.value for v in solutions.variables]
    rows: list[dict[str, Any]] = []
    truncated = False
    for row in solutions:
        if limit is not None and len(rows) >= limit:
            truncated = True
            break
        rows.append({v.value: _decode_term(ox, row[v]) for v in solutions.variables if row[v] is not None})
    out: dict[str, Any] = {"form": "select", "vars": variables, "rows": rows}
    if limit is not None:
        out["truncated"] = truncated
    return out
