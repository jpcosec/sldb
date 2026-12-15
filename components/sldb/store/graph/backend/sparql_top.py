"""Cláusulas de nivel superior de un predicado compilado a SPARQL."""

from __future__ import annotations

from sldb.store.graph.backend.rdf_iris import field_iri, model_iri
from sldb.store.graph.backend.sparql_expr import compile_expr
from sldb.store.graph.backend.sparql_paths import child_anchor, path_patterns
from sldb.store.graph.backend.sparql_terms import _Ctx, lit


def _top_model_clause(node: tuple, var: str, ctx: _Ctx) -> list[str] | None:
    if node[0] == "leaf" and node[2] == "model":
        return [f"{var} rdf:type/rdfs:subClassOf* <{model_iri(node[3][0])}> ."]
    return None


def _top_cmp_clause(node: tuple, var: str, ctx: _Ctx) -> list[str] | None:
    if node[0] != "leaf" or node[2] != "cmp" or node[3][1] != "=":
        return None
    l, _, r = node[3]
    if l[0] == "field" and r[0] == "literal" and l[1] not in ctx.list_fields and l[1] != "anchor_state" and not isinstance(r[1], list):
        return [f"{var} <{field_iri(l[1])}> {lit(r[1])} ."]
    return None


def _top_quant_clause(node: tuple, var: str, ctx: _Ctx) -> list[str] | None:
    if node[0] != "quant" or node[2] not in ("all", "none"):
        return None
    y = ctx.fresh("y")
    pats = " ".join(path_patterns(var, node[3], y, ctx))
    b_expr = compile_expr(node[4], y, ctx, child_anchor(var, y, node[3], node[4], ctx))
    inner = b_expr if node[2] == "none" else f"!({b_expr})"
    return [f"MINUS {{ {pats} FILTER({inner}) }}"]


def _emit_top_count(node: tuple, var: str, ctx: _Ctx) -> list[str]:
    _, _, path, body, op, term = node
    if term[0] != "literal" or isinstance(term[1], bool) or not isinstance(term[1], (int, float)):
        ctx.unsupported = True
        return ["FILTER(false)"]
    y, cnt, cz = ctx.fresh("y"), ctx.fresh("cnt"), ctx.fresh("cz")
    pats = " ".join(path_patterns(var, path, y, ctx))
    b_expr = compile_expr(body, y, ctx, child_anchor(var, y, path, body, ctx))
    sub = f"OPTIONAL {{ {{ SELECT {var} (COUNT(DISTINCT {y}) AS {cnt}) WHERE {{ {pats} FILTER({b_expr}) }} GROUP BY {var} }} }}"
    return [sub, f"BIND(COALESCE({cnt}, 0) AS {cz})", f"FILTER({cz} {op} {lit(term[1])})"]


def emit_top_clause(node: tuple, var: str, ctx: _Ctx) -> list[str]:
    for helper in (_top_model_clause, _top_cmp_clause, _top_quant_clause):
        result = helper(node, var, ctx)
        if result is not None:
            return result
    if node[0] == "count":
        return _emit_top_count(node, var, ctx)
    return [f"FILTER({compile_expr(node, var, ctx, None)})"]


