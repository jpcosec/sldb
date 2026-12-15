"""Patrones de camino SPARQL para cuantificadores del lenguaje de predicados."""

from __future__ import annotations

from sldb.store.graph.backend.rdf_iris import field_iri, rel_iri
from sldb.store.graph.backend.sparql_terms import _Ctx, uses_anchor_state


def child_anchor(src: str, dst: str, path: tuple, body: tuple, ctx: _Ctx) -> tuple[str, str] | None:
    """El `(variable, campo)` de `anchor_state` del destino, si el cuerpo lo lee."""
    if not uses_anchor_state(body):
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


def _step_patterns(ctx: _Ctx, cur: str, step: tuple, nxt: str) -> list[str]:
    pats = [f"{cur} {_step_expr(step)} {nxt} .", f"{nxt} s:docName {ctx.fresh('dn')} ."]
    if step[3]:
        pats.append(f"FILTER({nxt} != {cur})")
    return pats


def _multi_step_patterns(src: str, path: tuple, dst: str, ctx: _Ctx) -> list[str]:
    pats: list[str] = []
    cur = src
    for idx, step in enumerate(path):
        nxt = dst if idx == len(path) - 1 else ctx.fresh("m")
        pats.extend(_step_patterns(ctx, cur, step, nxt))
        cur = nxt
    return pats


def path_patterns(src: str, path: tuple, dst: str, ctx: _Ctx) -> list[str]:
    """Los patrones SPARQL de un camino (`field[:rel]...`, con cierre opcional)."""
    if len(path) == 1:
        return _step_patterns(ctx, src, path[0], dst)
    return _multi_step_patterns(src, path, dst, ctx)
