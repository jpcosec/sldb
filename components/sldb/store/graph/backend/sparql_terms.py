"""Términos, literales y contexto compartidos por el compilador SPARQL."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from sldb.store.graph.backend.rdf_iris import field_iri
from sldb.store.graph.language.predicate_ast import walk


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


def reject(ctx: _Ctx) -> str:
    """Marca el contexto como no soportado y devuelve el filtro falso."""
    ctx.unsupported = True
    return "false"


def lit(value: Any) -> str:
    """Un literal SPARQL para un escalar de Python."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return f"{json.dumps(str(value))}^^xsd:double"
    return json.dumps(str(value), ensure_ascii=False)


def _leaf_uses_anchor_state(sub: tuple) -> bool:
    if sub[0] == "leaf" and sub[2] in ("has", "nonempty") and sub[3][0] == "anchor_state":
        return True
    if sub[0] == "leaf" and sub[2] in ("in", "cmp", "regex"):
        return any(isinstance(p, tuple) and p == ("field", "anchor_state") for p in sub[3])
    return False


def uses_anchor_state(node: tuple) -> bool:
    """Si algún nodo del AST (`walk`) lee `anchor_state`."""
    return any(_leaf_uses_anchor_state(sub) for sub in walk(node))


def top_clauses(node: tuple) -> list[tuple]:
    """Las cláusulas de nivel superior de una conjunción."""
    if node[0] == "and":
        return top_clauses(node[2]) + top_clauses(node[3])
    return [node]


def field_ref(name: str, var: str, anchor: tuple[str, str] | None, ctx: _Ctx) -> tuple[str, str]:
    """`(variable, campo)` para un campo, resolviendo `anchor_state` contra el ancla."""
    if name == "anchor_state":
        if anchor is None:
            ctx.unsupported = True
            return var, name
        return anchor
    return var, name


def term_binding(term: tuple, var: str, ctx: _Ctx, anchor: tuple[str, str] | None) -> tuple[str, str]:
    """`(texto SPARQL, patrón)` para un término (literal o campo)."""
    if term[0] == "literal":
        return lit(term[1]), ""
    if term[0] == "field":
        v, fname = field_ref(term[1], var, anchor, ctx)
        out = ctx.fresh("f")
        return out, f"{v} <{field_iri(fname)}> {out} ."
    ctx.unsupported = True
    return "false", ""
