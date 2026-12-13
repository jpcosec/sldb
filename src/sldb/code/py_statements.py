"""Statements of a Python module or class body as facts: `name = value` (or `name: T = value`) is an
`assignment`, a bare call (`router.register(...)`) is a `call` named by its func. Read at the top of
the module and in the body of each class that is a fact (a nested `Meta` too); a statement under `if`,
`try` or a function is not one, like definitions. An assignment's value: a call gives `attrs.call`
`{func, args, kwargs}`; a list or tuple gives `attrs.items`, one `{func, args, kwargs}` or `{value}`
per item, plus `attrs.value` when no item is a call; anything else gives `attrs.value`, its text.
An augmented assignment (`urlpatterns += [...]`, `x -= 1`, any operator) is an `assignment` too, with
`attrs.op` (`'+='`) and its value read as with `=`. An assignment whose value calls a relational
Django field (`ForeignKey`, `OneToOneField`, `ManyToManyField`, as a positional or its `to=` keyword)
also carries `attrs.django_relation` `{kind, target, status, via, source}`: the destination resolved
to a string `'app.Model'`, to the fact id of a class extracted from the same file, through an import,
through `settings.<NAME>` read as a literal string in a `settings.py` of the scanned tree, or `self`
(the owning class); `target` is `None` and `status` is `"unresolved"` when no rule applies. A chained
one (`a = b = value`) gives one fact per name, each with the same value. Their ids come in the second
pass of `Ids` (`take_late`), after every module and definition. Not facts: a target that is not a plain name (`obj.attr = 1`, `p, q = f()`,
`x[0] = 1`; in a chain only those targets are skipped), an annotation without a value (`y: int`), an
expression statement that is not a call, and any statement under `if`, `for`, `with`, `try` or a def.
"""

from __future__ import annotations

import hashlib
from typing import Any

from sldb.code.facts import fact, key_of, rels
from sldb.code.ids import Ids
from sldb.code.py_calls import call_parts, py_arg
from sldb.code.readers import field_text, first_statement, py_end_line, py_norm, text

_SEQUENCES = {"list", "tuple", "expression_list"}
_RELATIONAL_FIELDS = {"ForeignKey", "OneToOneField", "ManyToManyField"}
_ASSIGNMENTS = {"assignment", "augmented_assignment"}


def statement_facts(owners: list[tuple[Any, str, str]], ctx: dict[str, Any], idgen: Ids) -> list[dict[str, Any]]:
    """Facts of the statements of each `(module or class node, owner id, owner qualified name)`."""
    out = []
    for node, oid, oq in owners:
        body = node if node.type == "module" else node.child_by_field_name("body")
        for stmt in body.named_children if body is not None else []:
            out.extend(_fact(*read, stmt, (oid, oq), ctx, idgen) for read in _reads(stmt, ctx["src"]))
    return out


def class_owners(items: list, names: dict, ids: dict) -> list[tuple[Any, str, str]]:
    """`(node, id, qualified name)` of each captured class that became a fact: the class-level owners."""
    return [(n, ids[key_of(n)], names[key_of(n)]) for cap, n in items if cap == "class" and key_of(n) in ids]


def _reads(stmt: Any, src: bytes) -> list[tuple[str, str, dict[str, Any]]]:
    """`(kind, name, attrs)` of each fact a statement gives: one call, one per assigned name, or none."""
    expr = first_statement(stmt) if stmt.type == "expression_statement" and stmt.named_child_count == 1 else None
    if expr is not None and expr.type == "call":
        parts = call_parts(expr, src)
        return [("call", parts["func"], {"call": parts})]
    if expr is None or expr.type not in _ASSIGNMENTS or expr.child_by_field_name("right") is None:
        return []
    targets, value = _chain(expr)
    op = {"op": field_text(expr, src, "operator")} if expr.type == "augmented_assignment" else {}
    attrs = {**op, **value_attrs(value, src)}
    return [("assignment", text(t, src), attrs) for t in targets if t.type == "identifier"]


def _chain(expr: Any) -> tuple[list[Any], Any]:
    """The targets of `a = b = value` from left to right, and the value."""
    targets = []
    while expr.type in _ASSIGNMENTS and expr.child_by_field_name("right") is not None:
        targets.append(expr.child_by_field_name("left"))
        expr = expr.child_by_field_name("right")
    return targets, expr


def value_attrs(value: Any, src: bytes) -> dict[str, Any]:
    if value.type == "call":
        return {"call": call_parts(value, src)}
    if value.type not in _SEQUENCES:
        return {"value": py_norm(text(value, src))}
    items = [call_parts(i, src) if i.type == "call" else {"value": py_norm(text(i, src))} for i in value.named_children if i.type != "comment"]
    return {"items": items} if any("func" in i for i in items) else {"items": items, "value": py_norm(text(value, src))}


def _fact(kind: str, name: str, attrs: dict, stmt: Any, owner: tuple[str, str], ctx: dict[str, Any], idgen: Ids) -> dict[str, Any]:
    q, module, normalized = f"{owner[1]}.{name}" if owner[1] else name, ctx["module"], py_norm(text(stmt, ctx["src"]))
    full = {"native_kind": first_statement(stmt).type, "module": module, **attrs}
    relation = django_relation(attrs.get("call"), owner[1], ctx) if kind == "assignment" else None
    if relation is not None:
        full["django_relation"] = relation
    return idgen.take_late(f"{module}.{q}" if module else q, fact(kind=kind, name=name, qualified_name=q, path=ctx["rel"],
                span={"start_line": stmt.start_point[0] + 1, "end_line": py_end_line(stmt)}, source_hash=ctx["digest"], relations=rels(owner[0]),
                attrs=full,
                fingerprints={"signature": _sha(normalized), "shape": _sha(normalized.replace(name, "_", 1)), "docstring": None, "body": _sha(normalized)}))


def django_relation(call: dict[str, Any] | None, owner_q: str, ctx: dict[str, Any]) -> dict[str, Any] | None:
    """`{kind, target, status, via, source}` of a relational Django field call, or None for any other call.

    The destination is the call's first positional argument (or its `to=` keyword): a literal `'app.Model'`
    or `'self'`, a direct reference to a class extracted from the same file or through one of its imports,
    or `settings.<NAME>` whose literal string value a scanned `settings.py` declares (`ctx["settings"]`).
    Anything else stays `{"target": None, "status": "unresolved", "via": None}` with `source` the written
    argument, so a destination is never guessed.
    """
    if call is None:
        return None
    kind = call["func"].rsplit(".", 1)[-1]
    if kind not in _RELATIONAL_FIELDS:
        return None
    arg = call["args"][0] if call["args"] else call["kwargs"].get("to")
    out: dict[str, Any] = {"kind": kind, "target": None, "status": "unresolved", "via": None,
                           "source": arg["text"] if arg is not None else None}
    if arg is None:
        return out
    module = ctx["module"]
    owner_id = f"{module}.{owner_q}" if module and owner_q else owner_q or None
    if isinstance(arg.get("value"), str):
        value = arg["value"]
        if value == "self" and owner_id:
            return {**out, "target": owner_id, "status": "resolved", "via": "self"}
        if "." in value:
            return {**out, "target": value, "status": "resolved", "via": "literal"}
        return out
    written = ".".join(part.strip() for part in arg["text"].split("."))
    if written == "self" and owner_id:
        return {**out, "target": owner_id, "status": "resolved", "via": "self"}
    parts = written.split(".")
    if parts[0] == "settings" and len(parts) == 2:
        value = ctx.get("settings", {}).get(parts[1])
        if isinstance(value, str) and value:
            return {**out, "target": value, "status": "resolved", "via": "settings"}
        return out
    target = ctx.get("classes", {}).get(written) or ctx.get("class_names", {}).get(parts[-1])
    if target is None and parts[0] in ctx.get("imports", {}):
        target = ".".join([ctx["imports"][parts[0]], *parts[1:]])
    if target:
        return {**out, "target": target, "status": "resolved", "via": "reference"}
    return out


def settings_literals(rootn: Any, src: bytes) -> dict[str, str]:
    """The literal strings a module's top level assigns (`AUTH_USER_MODEL = 'app.Model'`), last one wins."""
    out: dict[str, str] = {}
    for stmt in rootn.named_children:
        expr = first_statement(stmt)
        if expr is None or expr.type != "assignment":
            continue
        left, right = expr.child_by_field_name("left"), expr.child_by_field_name("right")
        if left is None or right is None or left.type != "identifier":
            continue
        value = py_arg(right, src).get("value")
        if isinstance(value, str):
            out[text(left, src)] = value
    return out


def import_aliases(rootn: Any, src: bytes, module: str) -> dict[str, str]:
    """Top-level import bindings: local name -> dotted path it was imported from (relative `from`s resolved
    against `module`). Only what the file itself declares; a name absent here is not guessed."""
    out: dict[str, str] = {}
    package = module.rsplit(".", 1)[0] if "." in module else ""
    for stmt in rootn.named_children:
        if stmt.type == "import_statement":
            for node in stmt.children_by_field_name("name"):
                if node.type == "aliased_import":
                    out[field_text(node, src, "alias") or ""] = ".".join(p.strip() for p in field_text(node, src, "name").split("."))
                else:
                    out[text(node, src).split(".")[0]] = text(node, src).split(".")[0]
        elif stmt.type == "import_from_statement":
            base = _from_base(field_text(stmt, src, "module_name").strip(), package)
            for node in stmt.children_by_field_name("name"):
                local = field_text(node, src, "alias") if node.type == "aliased_import" else text(node, src)
                imported = field_text(node, src, "name") if node.type == "aliased_import" else text(node, src)
                if local and imported:
                    out[local] = f"{base}.{imported}" if base else imported
    return {k: v for k, v in out.items() if k and v}


def _from_base(module_name: str, package: str) -> str:
    if not module_name.startswith("."):
        return module_name
    level = len(module_name) - len(module_name.lstrip("."))
    parts = package.split(".") if package else []
    base = parts[:len(parts) - (level - 1)] if level > 1 else parts
    rest = module_name.lstrip(".")
    return ".".join([*base, rest] if rest else base)


def _sha(value: str) -> str:
    return "sha256:" + hashlib.sha256(value.encode("utf-8")).hexdigest()
