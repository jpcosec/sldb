"""Collect lexical declarations, imports, and annotations without execution."""
from __future__ import annotations

import ast

from .python_source_values import annotation_names, declared_id, frontmatter


class PythonSourceFacts(ast.NodeVisitor):
    """Visit one module and retain source-located static facts."""

    def __init__(self, module: str, path: str, digest: str, tree: ast.Module) -> None:
        self.module, self.path, self.digest = module, path, digest
        self.module_id = declared_id(tree, f"python:{module}")
        self.owners, self.symbols, self.imports, self.references = [self.module_id], [], [], []
        self.contexts: list[str] = []  # enclosing `if TYPE_CHECKING` / `if` / `try`, innermost last
        self.rebinds: list[dict] = []   # names assigned in a scope, to tell a shadowed import
        self.lazy_bindings = _lazy_bindings(tree)  # name map consulted by `__getattr__`: {exported: dotted target}

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self._declaration(node, "ClassDef")

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._declaration(node, "FunctionDef")

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._declaration(node, "AsyncFunctionDef")

    def _declaration(self, node, kind: str) -> None:
        parent, qualname = self.owners[-1], ".".join([item["name"] for item in self.symbols if item["id"] in self.owners[1:]] + [node.name])
        fact = self._symbol(node, kind, parent, qualname)
        self.symbols.append(fact); self.owners.append(fact["id"]); self.generic_visit(node); self.owners.pop()

    def _symbol(self, node, kind, parent, qualname) -> dict:
        fallback = f"python:{self.module}:{qualname}"
        return {"id": declared_id(node, fallback), "parent": parent, "name": node.name, "kind": kind,
                "metadata": frontmatter(node), "line": node.lineno, "end": node.end_lineno}

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            self._binding(node, alias.name, None, alias.asname, 0)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        for alias in node.names:
            self._binding(node, node.module or "", alias.name, alias.asname, node.level)

    def _binding(self, node, module, name, alias, level) -> None:
        local = alias or (name or module.split(".")[0])
        self.imports.append({"owner": self.owners[-1], "module": module, "name": name, "alias": alias,
                             "local": local, "level": level, "line": node.lineno, "end": node.end_lineno,
                             **({"context": list(self.contexts)} if self.contexts else {})})

    def visit_If(self, node: ast.If) -> None:
        """An import under a condition is evidence that it may run, not that it does."""
        test = ast.unparse(node.test)
        self._within("type_checking" if test in ("TYPE_CHECKING", "typing.TYPE_CHECKING") else "conditional", node)

    def visit_Try(self, node: ast.Try) -> None:
        self._within("try", node)

    def _within(self, context: str, node: ast.AST) -> None:
        self.contexts.append(context); self.generic_visit(node); self.contexts.pop()

    def visit_Assign(self, node: ast.Assign) -> None:
        for target in node.targets:
            self.rebinds += [{"owner": self.owners[-1], "name": n.id, "line": node.lineno} for n in ast.walk(target) if isinstance(n, ast.Name)]
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if isinstance(node.target, ast.Name):
            self._references(node.target.id, node.annotation, node)
        self.generic_visit(node)

    def _references(self, site: str, annotation: ast.AST, node: ast.AST) -> None:
        for name in annotation_names(annotation):
            self.references.append({"owner": self.owners[-1], "site": site, "name": name,
                                    "expression": ast.unparse(annotation), "line": node.lineno, "end": node.end_lineno})


def _lazy_bindings(tree: ast.Module) -> dict[str, str]:
    """`{exported name: dotted target}` from a module-level name map a lazy re-export consults:
    a dict of string literals assigned to a name its `__getattr__` reads, or to a `*lazy*` name.
    An unrelated dict is not a re-export, so it stays out however it is spelled."""
    consulted = {n.id for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "__getattr__"
                 for n in ast.walk(node) if isinstance(n, ast.Name)}
    found: dict[str, str] = {}
    for node in tree.body:
        targets, value = _assign_parts(node)
        entries = _str_dict(value)
        if entries and any(name in consulted or "lazy" in name.lower() for name in targets):
            found.update(entries)
    return found


def _assign_parts(node: ast.AST) -> tuple[list[str], ast.AST | None]:
    if isinstance(node, ast.Assign):
        return [t.id for t in node.targets if isinstance(t, ast.Name)], node.value
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        return [node.target.id], node.value
    return [], None


def _str_dict(value: ast.AST | None) -> dict[str, str]:
    if not isinstance(value, ast.Dict):
        return {}
    entries = {}
    for key, item in zip(value.keys, value.values):
        if not (isinstance(key, ast.Constant) and isinstance(key.value, str) and isinstance(item, ast.Constant) and isinstance(item.value, str)):
            return {}
        entries[key.value] = item.value
    return entries
