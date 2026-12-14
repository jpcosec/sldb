"""Calls in TypeScript/JavaScript source as text, with no type or import resolved, in the form of
Python's (`py_calls`): the calls a function, hook or component makes (`fetch`, `axios.get`,
`api.posts.create`), one `{name, line, first_arg, options}` per call in source order. `name` is the whole
called expression, unsplit, in the canonical form of `ts_callee` (built from the tree: no whitespace,
no `await`, no type arguments, `()` for a call in the chain, `(fn)`, `[]`, and for a chain starting
at an array, an object, a binary/ternary expression, a literal or a `new`, the fixed markers `[...]`,
`{...}`, `(expr)`, `(lit)` or `Clase()` of `ts_callee`) and `canonical: true`, or, for a chain that
starts at anything else (a unary expression...), its collapsed text (`ts_loose`) and
`canonical: false`; `first_arg` is a first
argument that is a string or a template without `${...}`, without its quotes or backticks (escapes
as written), else None; `options` is the plain string-literal values of a second argument that is an
object literal, keyed by its named keys (an identifier or a string literal), {} otherwise. Like a
nested `def` in Python, a nested `function`, generator or `class` declaration is not walked; an
arrow function or function expression is (a callback, an inline handler), like a `lambda`. `new X()`
is not a call.
"""

from __future__ import annotations

from typing import Any

from sldb.code.readers import first_statement, text
from sldb.code.ts_callee import call_name

_NESTED = {"function_declaration", "generator_function_declaration", "class_declaration", "class"}
_LITERALS = {"string", "template_string"}


def body_nodes(fn: Any) -> list[Any]:
    """The nodes of a function's body in source order (pre-order), without entering a nested declaration."""
    out, stack = [], [fn.child_by_field_name("body")]
    while stack:
        n = stack.pop()
        if n is None or n.type in _NESTED:
            continue
        out.append(n)
        stack.extend(reversed(n.named_children))
    return out


def callee(call: Any, src: bytes) -> tuple[str, bool]:
    """`(name, canonical)` of the `function` field (`ts_callee`); the grammar reads `await f<T>(...)` as
    a call whose function is `await f`, and `call_name` sees through that `await`."""
    return call_name(call.child_by_field_name("function"), src)


def _string_literal(node: Any, src: bytes) -> str | None:
    if node is None or node.type not in _LITERALS or any(c.type == "template_substitution" for c in node.named_children):
        return None
    return text(node, src)[1:-1]


def _arguments(call: Any) -> list[Any]:
    args = call.child_by_field_name("arguments")
    return [c for c in args.named_children if c.type != "comment"] if args is not None and args.type == "arguments" else []


def first_arg(call: Any, src: bytes) -> str | None:
    args = call.child_by_field_name("arguments")
    lit = first_statement(args) if args is not None and args.type == "arguments" else args
    return _string_literal(lit, src)


def options(call: Any, src: bytes) -> dict[str, str]:
    """The string-literal entries of a second argument that is an object literal, {} otherwise
    (a key that is an identifier or a string literal, a value that is a plain string literal)."""
    args = _arguments(call)
    if len(args) < 2 or args[1].type != "object":
        return {}
    out: dict[str, str] = {}
    for pair in args[1].named_children:
        if pair.type == "pair" and (entry := _pair_entry(pair, src)) is not None:
            out[entry[0]] = entry[1]
    return out


def _pair_entry(pair: Any, src: bytes) -> tuple[str, str] | None:
    """`(key, value)` literales de un par de objeto, o None si la clave o el valor no son un string literal."""
    key, value = pair.child_by_field_name("key"), _string_literal(pair.child_by_field_name("value"), src)
    name = text(key, src) if key is not None and key.type == "property_identifier" else _string_literal(key, src)
    return (name, value) if name is not None and value is not None else None


def body_calls(nodes: list[Any], src: bytes) -> list[dict[str, Any]]:
    """`{name, line, first_arg, options, canonical}` of each call among `nodes`, in source order."""
    return [_call(n, src) for n in nodes if n.type == "call_expression"]


def _call(node: Any, src: bytes) -> dict[str, Any]:
    name, canonical = callee(node, src)
    return {"name": name, "line": node.start_point[0] + 1, "first_arg": first_arg(node, src),
            "options": options(node, src), "canonical": canonical}
