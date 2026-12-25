"""Compile `sldb` predicate ASTs and `RuleDoc` predicates into SPARQL 1.1 queries."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

from sldb.store.graph.backend.rdf_iris import DEFAULT_PREFIXES, field_iri, model_iri, rel_iri, tag_iri
from sldb.store.graph.language.predicate_ast import Predicate, substitutions, walk
from sldb.store.graph.language.predicate_parser import parse_predicate

_PY_ONLY_RE = re.compile(r"\(\?P<|\(\?<=|\(\?<!")


@dataclass
class _Ctx:
    list_fields: frozenset[str]
    list_anchor_fields: frozenset[str]
    counter: int = 0
    unsupported: bool = False

    def fresh(self, stem: str = "v") -> str:
        name = f"?_{stem}{self.counter}"
        self.counter += 1
        return name


def _lit(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return f"{json.dumps(str(value))}^^xsd:double"
    return json.dumps(str(value), ensure_ascii=False)


def _uses_anchor_state(node: tuple) -> bool:
    for sub in walk(node):
        if sub[0] == "leaf" and sub[2] in ("has", "nonempty") and sub[3][0] == "anchor_state":
            return True
        if sub[0] == "leaf" and sub[2] in ("in", "cmp", "regex"):
            for part in sub[3]:
                if isinstance(part, tuple) and part == ("field", "anchor_state"):
                    return True
    return False


def _top_clauses(node: tuple) -> list[tuple]:
    if node[0] == "and":
        return _top_clauses(node[2]) + _top_clauses(node[3])
    return [node]


def _field_ref(name: str, var: str, anchor: tuple[str, str] | None, ctx: _Ctx) -> tuple[str, str]:
    if name == "anchor_state":
        if anchor is None:
            ctx.unsupported = True
            return var, name
        return anchor
    return var, name


def _child_anchor(src: str, dst: str, path: tuple, body: tuple, ctx: _Ctx) -> tuple[str, str] | None:
    if not _uses_anchor_state(body):
        return None
    if len(path) != 1 or path[0][0] != "field" or path[0][1] in ctx.list_anchor_fields:
        ctx.unsupported = True
        return None
    _, fname, inverse, closure = path[0]
    if not inverse and closure:
        ctx.unsupported = True
        return None
    return (dst if inverse else src), f"{fname}__anchor_state"


def _step_expr(step: tuple) -> str:
    kind, name, inverse, closure = step
    pred = f"<{rel_iri(name)}>" if kind == "rel" else f"<{field_iri(name)}>"
    base = f"(^{pred})" if inverse else pred
    return f"{base}+" if closure else base


def _path_patterns(src: str, path: tuple, dst: str, ctx: _Ctx) -> list[str]:
    if len(path) == 1:
        pats = [f"{src} {_step_expr(path[0])} {dst} .", f"{dst} s:docName {ctx.fresh('dn')} ."]
        return [*pats, f"FILTER({dst} != {src})"] if path[0][3] else pats
    pats: list[str] = []
    cur = src
    for idx, step in enumerate(path):
        nxt = dst if idx == len(path) - 1 else ctx.fresh("m")
        pats.extend([f"{cur} {_step_expr(step)} {nxt} .", f"{nxt} s:docName {ctx.fresh('dn')} ."])
        if step[3]:
            pats.append(f"FILTER({nxt} != {cur})")
        cur = nxt
    return pats


def _compile_leaf(kind: str, args: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    if kind in ("has", "nonempty"):
        v, fname = _field_ref(args[0], var, anchor, ctx)
        if kind == "has":
            return f"EXISTS {{ {v} s:hasField {_lit(fname)} }}"
        return f"EXISTS {{ {v} s:hasField {_lit(fname)} . {v} <{field_iri(fname)}> {ctx.fresh('ne')} }}"
    if kind == "model":
        return f"EXISTS {{ {var} rdf:type/rdfs:subClassOf* <{model_iri(args[0])}> }}"
    if kind == "model_tag":
        scope = "(skos:broader|skos:exactMatch|^skos:exactMatch)*"
        return f"EXISTS {{ {var} rdf:type/s:modelTag/{scope} <{tag_iri(args[0])}> }}"
    if kind == "regex":
        return _compile_regex(args, var, ctx, anchor)
    if kind == "in":
        return _compile_in(args, var, ctx, anchor)
    if kind == "cmp":
        return _compile_cmp(args, var, ctx, anchor)
    ctx.unsupported = True
    return "false"


def _compile_regex(args: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    pat = args[1].pattern
    if _PY_ONLY_RE.search(pat):
        ctx.unsupported = True
        return "false"
    if args[0] == ("field", "doc"):
        rx = ctx.fresh("rx")
        return f"EXISTS {{ {var} s:docName {rx} . FILTER(REGEX({rx}, {_lit(pat)})) }}"
    if args[0][0] != "field" or args[0][1] in ctx.list_fields:
        ctx.unsupported = True
        return "false"
    v, fname = _field_ref(args[0][1], var, anchor, ctx)
    rx = ctx.fresh("rx")
    return f"EXISTS {{ {v} <{field_iri(fname)}> {rx} . FILTER(REGEX(STR({rx}), {_lit(pat)})) }}"


def _compile_in(args: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    left, right = args
    if left[0] != "field" or right[0] != "literal" or not isinstance(right[1], list):
        ctx.unsupported = True
        return "false"
    if left[1] in ctx.list_fields:
        ctx.unsupported = True
        return "false"
    if not right[1]:
        return "false"
    v, fname = _field_ref(left[1], var, anchor, ctx)
    val = ctx.fresh("in")
    items = ", ".join(_lit(x) for x in right[1])
    return f"EXISTS {{ {v} <{field_iri(fname)}> {val} . FILTER({val} IN ({items})) }}"


def _compile_cmp(args: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    left, op, right = args
    for side in (left, right):
        if side[0] == "field" and side[1] in ctx.list_fields:
            ctx.unsupported = True
            return "false"
        if side[0] == "literal" and isinstance(side[1], list):
            ctx.unsupported = True
            return "false"
    l_var, l_txt = _term_binding(left, var, ctx, anchor)
    r_var, r_txt = _term_binding(right, var, ctx, anchor)
    binds = " ".join(p for p in (l_txt, r_txt) if p)
    return f"EXISTS {{ {binds} FILTER({l_var} {op} {r_var}) }}"


def _term_binding(term: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> tuple[str, str]:
    if term[0] == "literal":
        return _lit(term[1]), ""
    if term[0] == "field":
        v, fname = _field_ref(term[1], var, anchor, ctx)
        out = ctx.fresh("f")
        return out, f"{v} <{field_iri(fname)}> {out} ."
    ctx.unsupported = True
    return "false", ""


def _compile_expr(node: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    tag = node[0]
    if tag == "and":
        return f"({_compile_expr(node[2], var, ctx, anchor)} && {_compile_expr(node[3], var, ctx, anchor)})"
    if tag == "or":
        return f"({_compile_expr(node[2], var, ctx, anchor)} || {_compile_expr(node[3], var, ctx, anchor)})"
    if tag == "not":
        return f"!({_compile_expr(node[2], var, ctx, anchor)})"
    if tag == "quant":
        return _compile_quant(node[2], node[3], node[4], var, ctx, anchor)
    if tag == "leaf":
        return _compile_leaf(node[2], node[3], var, ctx, anchor)
    ctx.unsupported = True
    return "false"


def _compile_quant(qkind: str, path: tuple, body: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> str:
    if anchor is not None and _uses_anchor_state(body):
        ctx.unsupported = True
    y = ctx.fresh("y")
    pats = " ".join(_path_patterns(var, path, y, ctx))
    ca = _child_anchor(var, y, path, body, ctx)
    b_expr = _compile_expr(body, y, ctx, ca)
    if qkind == "any":
        return f"EXISTS {{ {pats} FILTER({b_expr}) }}"
    if qkind == "none":
        return f"!EXISTS {{ {pats} FILTER({b_expr}) }}"
    return f"!EXISTS {{ {pats} FILTER(!({b_expr})) }}"


def _emit_top_clause(node: tuple, var: str, ctx: _Ctx) -> list[str]:
    if node[0] == "leaf" and node[2] == "model":
        return [f"{var} rdf:type/rdfs:subClassOf* <{model_iri(node[3][0])}> ."]
    if node[0] == "leaf" and node[2] == "cmp" and node[3][1] == "=":
        l, _, r = node[3]
        if l[0] == "field" and r[0] == "literal" and l[1] not in ctx.list_fields and l[1] != "anchor_state" and not isinstance(r[1], list):
            return [f"{var} <{field_iri(l[1])}> {_lit(r[1])} ."]
    if node[0] == "quant" and node[2] in ("all", "none"):
        y = ctx.fresh("y")
        pats = " ".join(_path_patterns(var, node[3], y, ctx))
        ca = _child_anchor(var, y, node[3], node[4], ctx)
        b_expr = _compile_expr(node[4], y, ctx, ca)
        inner = b_expr if node[2] == "none" else f"!({b_expr})"
        return [f"MINUS {{ {pats} FILTER({inner}) }}"]
    if node[0] == "count":
        return _emit_top_count(node, var, ctx)
    return [f"FILTER({_compile_expr(node, var, ctx, None)})"]


def _emit_top_count(node: tuple, var: str, ctx: _Ctx) -> list[str]:
    _, _, path, body, op, term = node
    if term[0] != "literal" or isinstance(term[1], bool) or not isinstance(term[1], (int, float)):
        ctx.unsupported = True
        return ["FILTER(false)"]
    y, cnt, cz = ctx.fresh("y"), ctx.fresh("cnt"), ctx.fresh("cz")
    pats = " ".join(_path_patterns(var, path, y, ctx))
    ca = _child_anchor(var, y, path, body, ctx)
    b_expr = _compile_expr(body, y, ctx, ca)
    sub = f"OPTIONAL {{ {{ SELECT {var} (COUNT(DISTINCT {y}) AS {cnt}) WHERE {{ {pats} FILTER({b_expr}) }} GROUP BY {var} }} }}"
    return [sub, f"BIND(COALESCE({cnt}, 0) AS {cz})", f"FILTER({cz} {op} {_lit(term[1])})"]


def compile_predicate(
    predicate: Predicate | str,
    *,
    list_fields: frozenset[str] = frozenset(),
    list_anchor_fields: frozenset[str] = frozenset(),
) -> str | None:
    """Compile a `Predicate` into a `SELECT DISTINCT ?this` SPARQL 1.1 query, or `None` on fallback."""
    parsed = predicate if isinstance(predicate, Predicate) else parse_predicate(str(predicate))
    if substitutions(parsed.root):
        return None
    ctx = _Ctx(list_fields=list_fields, list_anchor_fields=list_anchor_fields)
    body = [f"?this s:docName {ctx.fresh('thisdn')} ."]
    for clause in _top_clauses(parsed.root):
        body.extend(_emit_top_clause(clause, "?this", ctx))
    if ctx.unsupported:
        return None
    return f"{DEFAULT_PREFIXES}SELECT DISTINCT ?this WHERE {{\n  " + "\n  ".join(body) + "\n}"


def compile_rule(
    subject: str,
    where: str,
    condition: str,
    *,
    list_fields: frozenset[str] = frozenset(),
    list_anchor_fields: frozenset[str] = frozenset(),
) -> str | None:
    """Compile a `RuleDoc` into a `SELECT DISTINCT ?this` query returning violating documents."""
    sub_p, cond_p = parse_predicate(subject), parse_predicate(condition)
    where_p = parse_predicate(where) if where and where.strip() else None
    if any(substitutions(p.root) for p in (sub_p, cond_p) if p) or (where_p and substitutions(where_p.root)):
        return None
    ctx = _Ctx(list_fields=list_fields, list_anchor_fields=list_anchor_fields)
    scope_pats = [f"?this s:docName {ctx.fresh('thisdn')} ."]
    for clause in _top_clauses(sub_p.root) + (_top_clauses(where_p.root) if where_p else []):
        scope_pats.extend(_emit_top_clause(clause, "?this", ctx))
    scope = " ".join(scope_pats)
    branches = [_negate_clause(clause, scope, ctx) for clause in _top_clauses(cond_p.root)]
    if ctx.unsupported:
        return None
    union = "\n  UNION\n  ".join(f"{{ {b} }}" for b in branches)
    return f"{DEFAULT_PREFIXES}SELECT DISTINCT ?this WHERE {{\n  {union}\n}}"


def _negate_clause(clause: tuple, scope: str, ctx: _Ctx) -> str:
    if clause[0] == "quant" and clause[2] in ("any", "all", "none"):
        y = ctx.fresh("y")
        pats = " ".join(_path_patterns("?this", clause[3], y, ctx))
        ca = _child_anchor("?this", y, clause[3], clause[4], ctx)
        b_expr = _compile_expr(clause[4], y, ctx, ca)
        if clause[2] == "any":
            return f"{scope} MINUS {{ {pats} FILTER({b_expr}) }}"
        if clause[2] == "all":
            return f"{scope} {pats} FILTER(!({b_expr}))"
        return f"{scope} {pats} FILTER({b_expr})"
    return f"{scope} FILTER(!({_compile_expr(clause, '?this', ctx, None)}))"
