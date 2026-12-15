"""Compilación de hojas del predicado (`has`, `model`, `cmp`, `in`, regex) a SPARQL."""

from __future__ import annotations

import re
from typing import Any, Callable

from sldb.store.graph.backend.rdf_iris import field_iri, model_iri, tag_iri
from sldb.store.graph.backend.sparql_terms import _Ctx, field_ref, lit, reject, term_binding

_PY_ONLY_RE = re.compile(r"\(\?P<|\(\?<=|\(\?<!")
_Leaf = Callable[[tuple, str, _Ctx, tuple[str, str] | None], str]


def _leaf_has(args: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    v, fname = field_ref(args[0], var, anchor, ctx)
    return f"EXISTS {{ {v} s:hasField {lit(fname)} }}"


def _leaf_nonempty(args: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    v, fname = field_ref(args[0], var, anchor, ctx)
    return f"EXISTS {{ {v} s:hasField {lit(fname)} . {v} <{field_iri(fname)}> {ctx.fresh('ne')} }}"


def _leaf_model(args: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    return f"EXISTS {{ {var} rdf:type/rdfs:subClassOf* <{model_iri(args[0])}> }}"


def _leaf_model_tag(args: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    scope = "(skos:broader|skos:exactMatch|^skos:exactMatch)*"
    return f"EXISTS {{ {var} rdf:type/s:modelTag/{scope} <{tag_iri(args[0])}> }}"


def _compile_regex(args: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    if _PY_ONLY_RE.search(args[1].pattern):
        return reject(ctx)
    if args[0] == ("field", "doc"):
        rx = ctx.fresh("rx")
        return f"EXISTS {{ {var} s:docName {rx} . FILTER(REGEX({rx}, {lit(args[1].pattern)})) }}"
    if args[0][0] != "field" or args[0][1] in ctx.list_fields:
        return reject(ctx)
    v, fname = field_ref(args[0][1], var, anchor, ctx)
    rx = ctx.fresh("rx")
    return f"EXISTS {{ {v} <{field_iri(fname)}> {rx} . FILTER(REGEX(STR({rx}), {lit(args[1].pattern)})) }}"


def _compile_in(args: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    left, right = args
    if left[0] != "field" or right[0] != "literal" or not isinstance(right[1], list):
        return reject(ctx)
    if left[1] in ctx.list_fields:
        return reject(ctx)
    if not right[1]:
        return "false"
    return _in_expr(left, right[1], var, ctx, anchor)


def _in_expr(left: tuple, values: list, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    v, fname = field_ref(left[1], var, anchor, ctx)
    val = ctx.fresh("in")
    items = ", ".join(lit(x) for x in values)
    return f"EXISTS {{ {v} <{field_iri(fname)}> {val} . FILTER({val} IN ({items})) }}"


def _compile_cmp(args: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    left, op, right = args
    if _cmp_unsupported(left, ctx) or _cmp_unsupported(right, ctx):
        return reject(ctx)
    l_var, l_txt = term_binding(left, var, ctx, anchor)
    r_var, r_txt = term_binding(right, var, ctx, anchor)
    binds = " ".join(p for p in (l_txt, r_txt) if p)
    return f"EXISTS {{ {binds} FILTER({l_var} {op} {r_var}) }}"


def _cmp_unsupported(side: tuple, ctx: _Ctx) -> bool:
    if side[0] == "field" and side[1] in ctx.list_fields:
        return True
    return side[0] == "literal" and isinstance(side[1], list)


_LEAF_HANDLERS: dict[str, _Leaf] = {
    "has": _leaf_has, "nonempty": _leaf_nonempty, "model": _leaf_model,
    "model_tag": _leaf_model_tag, "regex": _compile_regex, "in": _compile_in, "cmp": _compile_cmp,
}


def compile_leaf(kind: str, args: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    """La expresión SPARQL de una hoja, o `false` (con el contexto marcado) si no compila."""
    handler = _LEAF_HANDLERS.get(kind)
    return handler(args, var, ctx, anchor) if handler is not None else reject(ctx)
