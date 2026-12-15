"""The JSX attributes of a component that bind an event to a handler, without knowing any framework:
an attribute whose name is `on` followed by an uppercase letter (`onClick`, not `only`) and whose
value is `{identifier}` (`onClick={handleSave}` gives `handleSave`), `{call(...)}` or a function whose
body is a call (`{() => save(x)}`, `{() => { save(x); }}`), which give the called expression (`save`). Anything else (a member
expression, a string, a spread) is not a handler. `element` is the tag's name as written
(`button`, `Button`, `Form.Item`). A call's handler is named as `ts_callee` names it; a
non-canonical one is listed but gets no `calls` relation (`lang_ts`). Each handler also carries
`calls`: the callees (named as `ts_callee` names them) of every call inside its inline function's
body, in source order, so each handler names the calls that are its own; for `{identifier}` and
`{call(...)}` it is `[handler]`. And `attributes`: the string-literal values (`"x"` or `{'x'}`, escapes as written) of the same
element's `data-testid`, `aria-label`, `role`, `name`, `type`, `id` or `title` attributes;
a non-literal or valueless attribute is omitted.

Router facts ride on the containing fact (`jsx_routes_links`): each element named `Route` gives
`{path, component, line}` — `path` the string-literal value of its `path` attribute (`None` when
absent, as in an index route, or not a literal) and `component` the name of the element of its
`element` attribute (`{<Home />}` gives `Home`, `{Home}` gives `Home`; anything else `None`) —
and each `Link`/`NavLink` gives `{element, to, line}` with `to` likewise the literal value of
its `to` attribute or `None`. The names are read as written, with no import resolved.
"""

from __future__ import annotations

from typing import Any

from sldb.code.readers import field_text, first_statement, text
from sldb.code.ts_calls import body_nodes, callee

_FUNCTIONS = {"arrow_function", "function_expression", "function"}
_STATIC = {"data-testid", "aria-label", "role", "name", "type", "id", "title"}


def jsx_handlers(nodes: list[Any], src: bytes) -> list[dict[str, Any]]:
    """`{element, attribute, handler, calls, attributes}` of each handler attribute among `nodes`, in source order."""
    out = []
    for n in nodes:
        name = text(n.named_children[0], src) if n.type == "jsx_attribute" else ""
        found = _handler(n.named_children[-1], src) if _is_event(name) and n.named_child_count == 2 else None
        if found is not None:
            handler, calls = found
            out.append({"element": field_text(n.parent, src, "name"), "attribute": name, "handler": handler, "calls": calls,
                        "attributes": _attributes(n.parent, src)})
    return out


def _attributes(element: Any, src: bytes) -> dict[str, str]:
    """The string-literal values of `element`'s static attributes; the rest is omitted."""
    out = {}
    for child in element.named_children if element is not None else []:
        if child.type != "jsx_attribute" or child.named_child_count != 2:
            continue
        name = text(child.named_children[0], src)
        value = literal_value(child.named_children[-1], src) if name in _STATIC else None
        if value is not None:
            out[name] = value
    return out


def literal_value(value: Any, src: bytes) -> str | None:
    node = first_statement(value) if value.type == "jsx_expression" else value
    if node is None or node.type != "string":
        return None
    raw = text(node, src)
    return raw[1:-1] if len(raw) >= 2 else None


def _is_event(name: str) -> bool:
    return name.startswith("on") and name[2:3].isupper()


def _handler(value: Any, src: bytes) -> tuple[str, list[str]] | None:
    """`(handler, calls)`: `calls` is every callee of the inline function's body, or `[handler]`.

    `handler` is as before: the first call of the body (or the identifier / direct call).
    """
    expr = first_statement(value) if value.type == "jsx_expression" else None
    if expr is not None and expr.type in _FUNCTIONS:
        return _function_handler(expr, src)
    return _direct_handler(expr, src) if expr is not None else None


def _function_handler(expr: Any, src: bytes) -> tuple[str, list[str]] | None:
    """El handler de una función inline: su primera llamada, y todas las llamadas de su cuerpo."""
    inner = _inner_call(expr.child_by_field_name("body"))
    if inner is None:
        return None
    handler = callee(inner, src)[0]
    calls = [callee(n, src)[0] for n in body_nodes(expr) if n.type == "call_expression"]
    return handler, calls or [handler]


def _direct_handler(expr: Any, src: bytes) -> tuple[str, list[str]] | None:
    """El handler de un identificador o una llamada directa: ese nombre, como única llamada suya."""
    if expr.type not in ("identifier", "call_expression"):
        return None
    handler = text(expr, src) if expr.type == "identifier" else callee(expr, src)[0]
    return handler, [handler]


def _inner_call(body: Any) -> Any:
    """A function body's call: the body itself, or a block whose first statement is a call."""
    stmt = first_statement(body) if body is not None and body.type == "statement_block" else body
    inner = first_statement(stmt) if stmt is not None and stmt.type == "expression_statement" else stmt
    return inner if inner is not None and inner.type == "call_expression" else None
