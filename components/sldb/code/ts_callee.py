"""The name of a called TypeScript/JavaScript expression and whether it is canonical.

A chain that starts at an identifier, `this`, `super`, `import` or a function is canonical, built
from the tree,
not the text: identifiers and property names joined by `.` (`?.` and `!` when written), with no
whitespace, no `await` and no type arguments (`client\\n  .documents` gives `client.documents`). A
link of the chain that is itself a call is written `()` without its arguments (`fetch(url).then(cb).then`
gives `fetch().then().then`; `(await listDocuments(m)).slice` gives `listDocuments().slice`). An
anonymous function or IIFE as object is `(fn)`; an index access is `[]` (`?.[]` when optional).
Parentheses, `await`, `as`/`satisfies` and `x<T>` are seen through.

A chain that starts at an array, an object, a binary or ternary expression, a `new` or a literal is
also canonical, with a fixed marker for the starting expression instead of its text: `[...]` for an
array (`[...x].sort` gives `[...].sort`), `{...}` for an object,
`(expr)` for a binary, ternary or assignment expression (`(a ?? []).map` gives `(expr).map`), `(lit)` for a
literal (`'a b'.split`, `/re/.test` and `` `t${x}`.trim `` give `(lit).split`, `(lit).test`,
`(lit).trim`) and the constructor's canonical name plus `()` for a `new` (`new Set(xs).has` and
`new Foo.Bar(x).m` give `Set().has` and `Foo.Bar().m`; no `new`, no arguments, no type arguments).
The contents of an array, object, binary/ternary/assignment expression or literal are not read, just as a
call link drops its arguments and a subscript drops its index.

A chain that starts at anything else (a unary or update expression, a sequence...)
is not canonical: its name is the text of the called expression as `ts_loose` gives it
(`(!flag).toString`, `i++.toString()`), and the caller flags it `canonical: false`.
"""

from __future__ import annotations

from typing import Any

from sldb.code.readers import text
from sldb.code.ts_loose import loose_text

_LEAVES = {"identifier", "property_identifier", "private_property_identifier", "this", "super", "import"}
_FUNCTIONS = {"arrow_function", "function_expression", "function", "generator_function"}
_SEEN_THROUGH = {"await_expression", "parenthesized_expression", "as_expression", "satisfies_expression",
                 "instantiation_expression", "non_null_expression"}
_CHAIN = {"member_expression": "object", "subscript_expression": "object", "call_expression": "function"}
# Fixed markers for a starting expression whose text is not read (contents dropped, like the
# arguments of a call link or the index of a subscript): `[...]` an array, `{...}` an object,
# `(expr)` a binary, ternary or assignment expression, `(lit)` a literal.
_MARKERS = {"array": "[...]", "object": "{...}", "binary_expression": "(expr)", "ternary_expression": "(expr)",
            "assignment_expression": "(expr)", "augmented_assignment_expression": "(expr)"}
_LITERALS = {"string", "template_string", "regex", "number", "true", "false", "null", "undefined"}
_FIXED = {**_MARKERS, **dict.fromkeys(_LITERALS, "(lit)")}
_CANONICAL_ROOTS = _LEAVES | _FUNCTIONS | set(_FIXED) | {"new_expression"}


def call_name(node: Any, src: bytes) -> tuple[str, bool]:
    """`(name, canonical)` of `node`, the `function` field of a call."""
    root = _root(node)
    if root is not None and root.type in _CANONICAL_ROOTS:
        return _canonical(node, src), True
    return loose_text(node, src), False


def _root(node: Any) -> Any:
    """Where the chain starts: down objects, called functions and seen-through wrappers."""
    while node is not None:
        if node.type in _SEEN_THROUGH and node.named_child_count:
            node = node.named_children[0]
        elif node.type in _CHAIN:
            node = node.child_by_field_name(_CHAIN[node.type])
        else:
            return node
    return None


def _canonical(node: Any, src: bytes) -> str:
    kind = node.type
    if kind in _LEAVES:
        return text(node, src)
    if kind in _FUNCTIONS:
        return "(fn)"
    if kind in _FIXED:
        return _FIXED[kind]
    if kind in _SEEN_THROUGH:
        return _canonical(node.named_children[0], src) + ("!" if kind == "non_null_expression" else "")
    return _BUILDERS.get(kind, _expr)(node, src)


def _expr(node: Any, src: bytes) -> str:
    return "(expr)"


def _optional(node: Any) -> bool:
    return any(c.type == "optional_chain" for c in node.children)


def _member(node: Any, src: bytes) -> str:
    dot = "?." if _optional(node) else "."
    return _canonical(node.child_by_field_name("object"), src) + dot + text(node.child_by_field_name("property"), src)


def _subscript(node: Any, src: bytes) -> str:
    return _canonical(node.child_by_field_name("object"), src) + ("?.[]" if _optional(node) else "[]")


def _call(node: Any, src: bytes) -> str:
    return _canonical(node.child_by_field_name("function"), src) + "()"


def _new(node: Any, src: bytes) -> str:
    ctor = node.child_by_field_name("constructor")
    return (_canonical(ctor, src) if ctor is not None else "(expr)") + "()"


_BUILDERS = {"member_expression": _member, "subscript_expression": _subscript, "call_expression": _call,
            "new_expression": _new}
