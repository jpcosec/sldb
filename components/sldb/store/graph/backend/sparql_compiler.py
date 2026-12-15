"""Compila ASTs de predicados y predicados de `RuleDoc` a consultas SPARQL 1.1."""

from __future__ import annotations

from typing import Any

from sldb.store.graph.backend.rdf_iris import DEFAULT_PREFIXES
from sldb.store.graph.backend.sparql_expr import compile_expr
from sldb.store.graph.backend.sparql_paths import child_anchor, path_patterns
from sldb.store.graph.backend.sparql_terms import _Ctx, top_clauses
from sldb.store.graph.backend.sparql_top import emit_top_clause
from sldb.store.graph.language.predicate_ast import Predicate, substitutions
from sldb.store.graph.language.predicate_parser import parse_predicate


def _select_query(body: list[str]) -> str:
    return f"{DEFAULT_PREFIXES}SELECT DISTINCT ?this WHERE {{\n  " + "\n  ".join(body) + "\n}"


def compile_predicate(predicate: Predicate | str, *, list_fields: frozenset[str] = frozenset(), list_anchor_fields: frozenset[str] = frozenset()) -> str | None:
    """Compila un `Predicate` a `SELECT DISTINCT ?this`, o `None` si hace falta fallback."""
    parsed = predicate if isinstance(predicate, Predicate) else parse_predicate(str(predicate))
    if substitutions(parsed.root):
        return None
    ctx = _Ctx(list_fields=list_fields, list_anchor_fields=list_anchor_fields)
    body = [f"?this s:docName {ctx.fresh('thisdn')} ."]
    for clause in top_clauses(parsed.root):
        body.extend(emit_top_clause(clause, "?this", ctx))
    return None if ctx.unsupported else _select_query(body)


def _rule_scope(sub_p: Any, where_p: Any, ctx: _Ctx) -> str:
    pats = [f"?this s:docName {ctx.fresh('thisdn')} ."]
    clauses = top_clauses(sub_p.root) + (top_clauses(where_p.root) if where_p else [])
    for clause in clauses:
        pats.extend(emit_top_clause(clause, "?this", ctx))
    return " ".join(pats)


def _negate_quant(clause: tuple, scope: str, ctx: _Ctx) -> str:
    y = ctx.fresh("y")
    pats = " ".join(path_patterns("?this", clause[3], y, ctx))
    b_expr = compile_expr(clause[4], y, ctx, child_anchor("?this", y, clause[3], clause[4], ctx))
    if clause[2] == "any":
        return f"{scope} MINUS {{ {pats} FILTER({b_expr}) }}"
    if clause[2] == "all":
        return f"{scope} {pats} FILTER(!({b_expr}))"
    return f"{scope} {pats} FILTER({b_expr})"


def _negate_clause(clause: tuple, scope: str, ctx: _Ctx) -> str:
    if clause[0] == "quant" and clause[2] in ("any", "all", "none"):
        return _negate_quant(clause, scope, ctx)
    return f"{scope} FILTER(!({compile_expr(clause, '?this', ctx, None)}))"


def _parse_rule_parts(subject: str, where: str, condition: str) -> tuple | None:
    sub_p, cond_p = parse_predicate(subject), parse_predicate(condition)
    where_p = parse_predicate(where) if where and where.strip() else None
    parsed = [p for p in (sub_p, cond_p, where_p) if p]
    if any(substitutions(p.root) for p in parsed):
        return None
    return sub_p, cond_p, where_p


def compile_rule(subject: str, where: str, condition: str, *, list_fields: frozenset[str] = frozenset(), list_anchor_fields: frozenset[str] = frozenset()) -> str | None:
    """Compila un `RuleDoc` a un `SELECT DISTINCT` de violadores, o `None` si hace falta fallback."""
    parts = _parse_rule_parts(subject, where, condition)
    if parts is None:
        return None
    sub_p, cond_p, where_p = parts
    ctx = _Ctx(list_fields=list_fields, list_anchor_fields=list_anchor_fields)
    scope = _rule_scope(sub_p, where_p, ctx)
    branches = [_negate_clause(c, scope, ctx) for c in top_clauses(cond_p.root)]
    if ctx.unsupported:
        return None
    return f"{DEFAULT_PREFIXES}SELECT DISTINCT ?this WHERE {{\n  " + "\n  UNION\n  ".join(f"{{ {b} }}" for b in branches) + "\n}"
