"""JSX handlers: an `onX` attribute whose value is `{identifier}`, `{call(...)}` or an inline
function gives `handler` (first call) and `calls` (every callee of the body, `ts_callee`);
anything else is no handler. Each carries its element's literal `attributes` (`data-testid`,
`aria-label`, `role`, `name`, `type`, `id`, `title`). An `html` template (`ts_htm`) gives the same.
"""

from __future__ import annotations

from typing import Any

from sldb.code.readers import field_text, first_statement, text
from sldb.code.ts_calls import body_nodes, callee
from sldb.code.ts_htm import htm_elements

_FUNCTIONS = {"arrow_function", "function_expression", "function"}
_STATIC = {"data-testid", "aria-label", "role", "name", "type", "id", "title"}


def jsx_handlers(nodes: list[Any], src: bytes) -> list[dict[str, Any]]:
    """`{element, attribute, handler, calls, attributes}` of each handler attribute among `nodes`, in source order."""
    out = []
    for n in nodes:
        out.extend(_handlers_of(n, src))
    return out


def _handlers_of(node: Any, src: bytes) -> list[dict[str, Any]]:
    """The handlers of one node: an `html` template's elements, or a single JSX handler attribute."""
    if node.type == "call_expression":
        return _htm_handlers(node, src)
    name = text(node.named_children[0], src) if node.type == "jsx_attribute" else ""
    value = node.named_children[-1] if _is_event(name) and node.named_child_count == 2 else None
    expr = first_statement(value) if value is not None and value.type == "jsx_expression" else None
    found = _handler_of(expr, src) if expr is not None else None
    if found is None: return []
    handler, calls = found
    return [{"element": field_text(node.parent, src, "name"), "attribute": name, "handler": handler, "calls": calls,
             "attributes": _attributes(node.parent, src)}]


def _htm_handlers(call: Any, src: bytes) -> list[dict[str, Any]]:
    """The handlers of an `html` template's elements, like their JSX equivalents'."""
    out = []
    for element in htm_elements(call, src):
        for name, value in element["attrs"]:
            found = _handler_of(value[1], src) if value[0] == "expr" and _is_event(name) else None
            if found is not None:
                handler, calls = found
                out.append({"element": element["name"], "attribute": name, "handler": handler, "calls": calls,
                            "attributes": {n: v[1] for n, v in element["attrs"] if v[0] == "lit" and n in _STATIC}})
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


def _handler_of(expr: Any, src: bytes) -> tuple[str, list[str]] | None:
    """`(handler, calls)` of an unwrapped expression: an inline function's calls, or `[handler]`."""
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
