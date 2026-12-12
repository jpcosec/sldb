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
_LINKS = {"Link", "NavLink"}
_JSX_ELEMENTS = {"jsx_element", "jsx_self_closing_element"}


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


def jsx_routes_links(nodes: list[Any], src: bytes) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """`(routes, links)`: `{path, component, line}` of each `Route` element and `{element, to, line}` of each
    `Link`/`NavLink` among `nodes`, in source order (see the module docstring)."""
    routes, links = [], []
    for n in nodes:
        if n.type not in _JSX_ELEMENTS:
            continue
        opening = n.named_children[0] if n.type == "jsx_element" and n.named_children else n
        name = field_text(opening, src, "name")
        if name == "Route":
            routes.append({"path": _literal_of(opening, "path", src),
                           "component": _component_of(_attribute(opening, "element", src), src), "line": n.start_point[0] + 1})
        elif name in _LINKS:
            links.append({"element": name, "to": _literal_of(opening, "to", src), "line": n.start_point[0] + 1})
    return routes, links


def _attribute(opening: Any, name: str, src: bytes) -> Any:
    """The value node of `opening`'s attribute `name`, or None when absent or valueless."""
    for child in opening.named_children:
        if child.type == "jsx_attribute" and child.named_child_count == 2 and text(child.named_children[0], src) == name:
            return child.named_children[-1]
    return None


def _literal_of(opening: Any, name: str, src: bytes) -> str | None:
    value = _attribute(opening, name, src)
    return _literal(value, src) if value is not None else None


def _component_of(value: Any, src: bytes) -> str | None:
    """The component an `element` attribute serves: the tag name of its JSX value, or an identifier/member as written."""
    expr = first_statement(value) if value is not None and value.type == "jsx_expression" else value
    if expr is None:
        return None
    if expr.type in _JSX_ELEMENTS:
        opening = expr.named_children[0] if expr.type == "jsx_element" and expr.named_children else expr
        return field_text(opening, src, "name")
    return " ".join(text(expr, src).split()) if expr.type in ("identifier", "member_expression") else None


def _attributes(element: Any, src: bytes) -> dict[str, str]:
    """The string-literal values of `element`'s static attributes; the rest is omitted."""
    out = {}
    for child in element.named_children if element is not None else []:
        if child.type != "jsx_attribute" or child.named_child_count != 2:
            continue
        name = text(child.named_children[0], src)
        value = _literal(child.named_children[-1], src) if name in _STATIC else None
        if value is not None:
            out[name] = value
    return out


def _literal(value: Any, src: bytes) -> str | None:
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
        inner = _inner_call(expr.child_by_field_name("body"))
        if inner is None:
            return None
        handler = callee(inner, src)[0]
        calls = [callee(n, src)[0] for n in body_nodes(expr) if n.type == "call_expression"]
        return handler, calls or [handler]
    if expr is None or expr.type not in ("identifier", "call_expression"):
        return None
    handler = text(expr, src) if expr.type == "identifier" else callee(expr, src)[0]
    return handler, [handler]


def _inner_call(body: Any) -> Any:
    """A function body's call: the body itself, or a block whose first statement is a call."""
    stmt = first_statement(body) if body is not None and body.type == "statement_block" else body
    inner = first_statement(stmt) if stmt is not None and stmt.type == "expression_statement" else stmt
    return inner if inner is not None and inner.type == "call_expression" else None
