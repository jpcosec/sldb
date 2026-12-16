"""Los nombres que una interfaz de plugin exporta: su `__all__` literal, por AST."""

from __future__ import annotations

import ast


def exported_names(tree: ast.Module) -> set[str] | None:
    """El conjunto de `__all__` si el módulo lo declara literal; None si no lo declara."""
    for node in tree.body:
        names = _all_names(node)
        if names is not None:
            return names
    return None


def _all_names(node: ast.stmt) -> set[str] | None:
    target, value = _all_assignment(node)
    if target is None or value is None:
        return None
    return {elt.value for elt in value.elts if isinstance(elt, ast.Constant)}


def _all_assignment(node: ast.stmt) -> tuple[ast.expr | None, ast.expr | None]:
    if isinstance(node, ast.Assign) and _is_all(node.targets):
        return node.targets[0], _sequence(node.value)
    if isinstance(node, ast.AnnAssign) and _is_all([node.target]) and node.value is not None:
        return node.target, _sequence(node.value)
    return None, None


def _is_all(targets: list[ast.expr]) -> bool:
    return any(isinstance(t, ast.Name) and t.id == "__all__" for t in targets)


def _sequence(value: ast.expr) -> ast.List | ast.Tuple | None:
    return value if isinstance(value, (ast.List, ast.Tuple)) else None
