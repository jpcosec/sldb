"""Los enlaces perezosos de un módulo Python: el mapa de nombres que un `__getattr__` consulta."""

from __future__ import annotations

import ast


def _assign_parts(node: ast.AST) -> tuple[list[str], ast.AST | None]:
    """`(nombres asignados, valor)` de una asignación simple de nivel superior, o `([], None)`."""
    if isinstance(node, ast.Assign):
        return [t.id for t in node.targets if isinstance(t, ast.Name)], node.value
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        return [node.target.id], node.value
    return [], None


def _str_dict(value: ast.AST | None) -> dict[str, str]:
    """El dict de strings que `value` escribe tal cual, o `{}` si no es un dict de strings puros."""
    if not isinstance(value, ast.Dict):
        return {}
    entries = {}
    for key, item in zip(value.keys, value.values):
        if not (isinstance(key, ast.Constant) and isinstance(key.value, str) and isinstance(item, ast.Constant) and isinstance(item.value, str)):
            return {}
        entries[key.value] = item.value
    return entries


def _getattr_consulted_names(tree: ast.Module) -> set[str]:
    """Los nombres que el `__getattr__` del módulo consulta: los targets de su mapa perezoso."""
    return {n.id for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "__getattr__"
            for n in ast.walk(node) if isinstance(n, ast.Name)}


def lazy_bindings(tree: ast.Module) -> dict[str, str]:
    """`{exported name: dotted target}` from a module-level name map a lazy re-export consults:
    a dict of string literals assigned to a name its `__getattr__` reads, or to a `*lazy*` name.
    An unrelated dict is not a re-export, so it stays out however it is spelled."""
    consulted = _getattr_consulted_names(tree)
    found: dict[str, str] = {}
    for node in tree.body:
        targets, value = _assign_parts(node)
        entries = _str_dict(value)
        if entries and any(name in consulted or "lazy" in name.lower() for name in targets):
            found.update(entries)
    return found
