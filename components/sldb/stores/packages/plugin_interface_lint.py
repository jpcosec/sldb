"""Linteo de la interfaz de un plugin por AST (docs/architecture/plugins.md §6).

Cada función pública exportada (`__all__`, o toda función pública si no hay
`__all__`) necesita docstring, y ni su nombre ni sus parámetros pueden ser
nombres genéricos de sldb. El módulo del plugin no se importa.
"""

from __future__ import annotations

import ast
from pathlib import Path

from sldb.stores.packages.plugin_interface_exports import exported_names
from sldb.stores.packages.plugin_interface_generic_names import FORBIDDEN_NAMES
from sldb.stores.packages.plugin_interface_target import resolve_interface_path

FunctionDef = ast.FunctionDef | ast.AsyncFunctionDef


def lint_plugin_interface(target: str | Path) -> list[str]:
    """Los problemas de la interfaz de `target` (una ruta o un módulo punteado); [] si está limpia."""
    path = resolve_interface_path(target)
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError as exc:
        return [f"{path}: error de sintaxis: {exc}"]
    exported = exported_names(tree)
    return [problem for node in tree.body if _is_public(node, exported) for problem in _function_problems(node)]


def _is_public(node: ast.stmt, exported: set[str] | None) -> bool:
    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or node.name.startswith("_"):
        return False
    return exported is None or node.name in exported


def _function_problems(node: FunctionDef) -> list[str]:
    problems = []
    if not ast.get_docstring(node):
        problems.append(f"{node.name}: función pública sin docstring")
    if node.name in FORBIDDEN_NAMES:
        problems.append(f"{node.name}: nombre de función genérico de sldb prohibido")
    problems.extend(_parameter_problems(node))
    return problems


def _parameter_problems(node: FunctionDef) -> list[str]:
    return [
        f"{node.name}: parámetro genérico de sldb prohibido '{arg.arg}'"
        for arg in _parameters(node) if arg.arg in FORBIDDEN_NAMES
    ]


def _parameters(node: FunctionDef) -> list[ast.arg]:
    args = node.args
    params = list(args.posonlyargs) + list(args.args) + list(args.kwonlyargs)
    if args.vararg is not None:
        params.append(args.vararg)
    if args.kwarg is not None:
        params.append(args.kwarg)
    return params
