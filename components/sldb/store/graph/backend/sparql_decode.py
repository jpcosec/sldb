"""Decodificar términos y verbo inicial de un resultado SPARQL."""

from __future__ import annotations

import re
from typing import Any

from sldb.store.graph.backend.rdf_vocab import XSD_NS

_PROLOGUE_RE = re.compile(r"^\s*(?:BASE\s*<[^>]*>|PREFIX\s+[A-Za-z0-9_.\-]*:\s*<[^>]*>)\s*", re.IGNORECASE)


def _literal_value(term: Any) -> Any:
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


def decode_term(ox: Any, term: Any) -> Any:
    """Un término de pyoxigraph como valor JSON nativo."""
    if isinstance(term, ox.NamedNode):
        return term.value
    if isinstance(term, ox.BlankNode):
        return f"_:{term.value}"
    if isinstance(term, ox.Literal):
        return _literal_value(term)
    return str(term)


def _drop_comment(rest: str) -> str:
    if not rest.startswith("#"):
        return rest
    nl = rest.find("\n")
    return "" if nl == -1 else rest[nl + 1:].lstrip()


def _strip_prologue(rest: str) -> str:
    while rest:
        rest = _drop_comment(rest)
        match = _PROLOGUE_RE.match(rest)
        if not match:
            break
        rest = rest[match.end():].lstrip()
    return rest


def leading_verb(query: str) -> str:
    """El verbo SPARQL inicial, tras comentarios y prólogo BASE/PREFIX."""
    lines = [line for line in query.splitlines() if not line.lstrip().startswith("#")]
    rest = _strip_prologue("\n".join(lines).lstrip())
    word = re.match(r"([A-Za-z]+)", rest)
    return word.group(1).upper() if word else ""
