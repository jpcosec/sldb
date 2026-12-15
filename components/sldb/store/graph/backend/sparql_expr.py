"""Compilación de expresiones del predicado (`and`/`or`/`not`/cuantificadores) a SPARQL."""

from __future__ import annotations

from sldb.store.graph.backend.sparql_leaves import compile_leaf
from sldb.store.graph.backend.sparql_paths import child_anchor, path_patterns
from sldb.store.graph.backend.sparql_terms import _Ctx, reject, uses_anchor_state


def _compile_binary(node: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str | None:
    if node[0] == "and":
        return f"({compile_expr(node[2], var, ctx, anchor)} && {compile_expr(node[3], var, ctx, anchor)})"
    if node[0] == "or":
        return f"({compile_expr(node[2], var, ctx, anchor)} || {compile_expr(node[3], var, ctx, anchor)})"
    if node[0] == "not":
        return f"!({compile_expr(node[2], var, ctx, anchor)})"
    return None


def compile_expr(node: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    """La expresión SPARQL de un nodo del AST del predicado."""
    binary = _compile_binary(node, var, ctx, anchor)
    if binary is not None:
        return binary
    if node[0] == "quant":
        return _compile_quant(node[2], node[3], node[4], var, ctx, anchor)
    if node[0] == "leaf":
        return compile_leaf(node[2], node[3], var, ctx, anchor)
    return reject(ctx)


def _quant_result(qkind: str, pats: str, b_expr: str) -> str:
    if qkind == "any":
        return f"EXISTS {{ {pats} FILTER({b_expr}) }}"
    if qkind == "none":
        return f"!EXISTS {{ {pats} FILTER({b_expr}) }}"
    return f"!EXISTS {{ {pats} FILTER(!({b_expr})) }}"


def _compile_quant(qkind: str, path: tuple, body: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    if anchor is not None and uses_anchor_state(body):
        ctx.unsupported = True
    y = ctx.fresh("y")
    pats = " ".join(path_patterns(var, path, y, ctx))
    b_expr = compile_expr(body, y, ctx, child_anchor(var, y, path, body, ctx))
    return _quant_result(qkind, pats, b_expr)
