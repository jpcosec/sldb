"""Los enlaces que un módulo Python declara arriba de todo: qué strings asigna y qué nombres importa."""

from __future__ import annotations

from typing import Any

from sldb.code.py_calls import py_arg
from sldb.code.readers import field_text, first_statement, text


def _literal_assignment(stmt: Any, src: bytes) -> tuple[str, str] | None:
    """`(nombre, string)` de una asignación de nivel superior a un literal string, o None."""
    expr = first_statement(stmt)
    if expr is None or expr.type != "assignment":
        return None
    left, right = expr.child_by_field_name("left"), expr.child_by_field_name("right")
    if left is None or right is None or left.type != "identifier":
        return None
    value = py_arg(right, src).get("value")
    return (text(left, src), value) if isinstance(value, str) else None


def settings_literals(rootn: Any, src: bytes) -> dict[str, str]:
    """The literal strings a module's top level assigns (`AUTH_USER_MODEL = 'app.Model'`), last one wins."""
    out: dict[str, str] = {}
    for stmt in rootn.named_children:
        if assigned := _literal_assignment(stmt, src):
            out[assigned[0]] = assigned[1]
    return out


def import_aliases(rootn: Any, src: bytes, module: str) -> dict[str, str]:
    """Top-level import bindings: local name -> dotted path it was imported from (relative `from`s resolved
    against `module`). Only what the file itself declares; a name absent here is not guessed."""
    out: dict[str, str] = {}
    package = module.rsplit(".", 1)[0] if "." in module else ""
    for stmt in rootn.named_children:
        if stmt.type == "import_statement":
            _record_import_statement(stmt, src, out)
        elif stmt.type == "import_from_statement":
            _record_from_import(stmt, src, package, out)
    return {k: v for k, v in out.items() if k and v}


def _record_import_statement(stmt: Any, src: bytes, out: dict[str, str]) -> None:
    """Los enlaces de un `import x` / `import x.y as z` de nivel superior, sobre `out`."""
    for node in stmt.children_by_field_name("name"):
        if node.type == "aliased_import":
            out[field_text(node, src, "alias") or ""] = ".".join(p.strip() for p in field_text(node, src, "name").split("."))
        else:
            out[text(node, src).split(".")[0]] = text(node, src).split(".")[0]


def _record_from_import(stmt: Any, src: bytes, package: str, out: dict[str, str]) -> None:
    """Los enlaces de un `from .x import y [as z]` de nivel superior, con los relativos ya resueltos."""
    base = _from_base(field_text(stmt, src, "module_name").strip(), package)
    for node in stmt.children_by_field_name("name"):
        local = field_text(node, src, "alias") if node.type == "aliased_import" else text(node, src)
        imported = field_text(node, src, "name") if node.type == "aliased_import" else text(node, src)
        if local and imported:
            out[local] = f"{base}.{imported}" if base else imported


def _from_base(module_name: str, package: str) -> str:
    if not module_name.startswith("."):
        return module_name
    level = len(module_name) - len(module_name.lstrip("."))
    parts = package.split(".") if package else []
    base = parts[:len(parts) - (level - 1)] if level > 1 else parts
    rest = module_name.lstrip(".")
    return ".".join([*base, rest] if rest else base)
