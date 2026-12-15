"""Las rutas `Route` y los enlaces `Link`/`NavLink` de un JSX, con sus atributos literales."""

from __future__ import annotations

from typing import Any

from sldb.code.readers import field_text, first_statement, text
from sldb.code.ts_htm import htm_elements
from sldb.code.ts_jsx import literal_value

_LINKS = {"Link", "NavLink"}
_JSX_ELEMENTS = {"jsx_element", "jsx_self_closing_element"}


def _opening_element(n: Any) -> Any:
    """El nodo de apertura de un elemento JSX: el primer hijo en un `jsx_element`, el nodo mismo si se autocierra."""
    return n.named_children[0] if n.type == "jsx_element" and n.named_children else n


def jsx_routes_links(nodes: list[Any], src: bytes) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """`(routes, links)`: `{path, component, line}` of each `Route` element and `{element, to, line}` of each
    `Link`/`NavLink` among `nodes`, in source order (see `ts_jsx`)."""
    routes, links = [], []
    for n in nodes:
        if n.type == "call_expression":
            _htm_records(routes, links, n, src)
            continue
        if n.type not in _JSX_ELEMENTS:
            continue
        opening = _opening_element(n)
        _record_route_or_link(routes, links, n, opening, field_text(opening, src, "name"), src)
    return routes, links


def _htm_records(routes: list[dict[str, Any]], links: list[dict[str, Any]], call: Any, src: bytes) -> None:
    """Las rutas y enlaces de los elementos de un template `html`, como los de un JSX."""
    for element in htm_elements(call, src):
        if element["name"] == "Route":
            routes.append({"path": _htm_literal(element, "path"), "component": _htm_component(element, src), "line": element["line"]})
        elif element["name"] in _LINKS:
            links.append({"element": element["name"], "to": _htm_literal(element, "to"), "line": element["line"]})


def _htm_attr(element: dict[str, Any], name: str) -> tuple[str, Any] | None:
    """El valor de un atributo de un elemento `html`, o None si no está."""
    for attr_name, value in element["attrs"]:
        if attr_name == name:
            return value
    return None


def _htm_literal(element: dict[str, Any], name: str) -> str | None:
    """El valor literal del atributo `name` de un elemento `html`, o None si no es literal."""
    value = _htm_attr(element, name)
    return value[1] if value is not None and value[0] == "lit" else None


def _htm_component(element: dict[str, Any], src: bytes) -> str | None:
    """El componente que sirve el atributo `element` de un elemento `html`."""
    value = _htm_attr(element, "element")
    return _component_of_expr(value[1], src) if value is not None and value[0] == "expr" else None


def _record_route_or_link(routes, links, n, opening, name, src) -> None:
    """La ruta o el enlace que un elemento da, según sea `Route` o `Link`/`NavLink`."""
    if name == "Route":
        routes.append(_route(opening, n.start_point[0] + 1, src))
    elif name in _LINKS:
        links.append({"element": name, "to": _literal_of(opening, "to", src), "line": n.start_point[0] + 1})


def _route(opening: Any, line: int, src: bytes) -> dict[str, Any]:
    """`{path, component, line}` de un elemento `Route`, leídos tal cual están escritos."""
    return {"path": _literal_of(opening, "path", src),
            "component": _component_of(_attribute(opening, "element", src), src), "line": line}


def _attribute(opening: Any, name: str, src: bytes) -> Any:
    """The value node of `opening`'s attribute `name`, or None when absent or valueless."""
    for child in opening.named_children:
        if child.type == "jsx_attribute" and child.named_child_count == 2 and text(child.named_children[0], src) == name:
            return child.named_children[-1]
    return None


def _literal_of(opening: Any, name: str, src: bytes) -> str | None:
    """El valor literal del atributo `name` de `opening`, o None si no está o no es literal."""
    value = _attribute(opening, name, src)
    return literal_value(value, src) if value is not None else None


def _component_of(value: Any, src: bytes) -> str | None:
    """The component an `element` attribute serves: the tag name of its JSX value, or an identifier/member as written."""
    expr = first_statement(value) if value is not None and value.type == "jsx_expression" else value
    return _component_of_expr(expr, src)


def _component_of_expr(expr: Any, src: bytes) -> str | None:
    """The component an unwrapped `element` expression serves, read as written."""
    if expr is None:
        return None
    if expr.type in _JSX_ELEMENTS:
        return field_text(_opening_element(expr), src, "name")
    return " ".join(text(expr, src).split()) if expr.type in ("identifier", "member_expression") else None
