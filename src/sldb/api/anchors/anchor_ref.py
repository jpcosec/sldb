"""One parser for every anchor reference: `code:<path>::<symbol>` or `<path>#<section>`."""

from __future__ import annotations

from sldb.api.anchors.selection_sections import parse_text_ref
from sldb.models.code_ref import parse_code_ref


def graph_ref(path: str, element: str) -> str:
    return f"{path}#{element}"


def parse_graph_ref(ref: str) -> tuple[str, str] | None:
    """`(path, element)` of a `<path>#node/<id>` or `<path>#edge/<id>` graph reference, or None.

    The element keeps its `node/` or `edge/` prefix; an empty id is not a graph reference.
    """
    parsed = parse_text_ref(ref)
    if parsed is None:
        return None
    path, element = parsed
    head, _, ident = element.partition("/")
    return (path, element) if head in ("node", "edge") and ident else None


def parse_anchor_ref(ref: str) -> dict[str, str] | None:
    """`{kind, source, node}` of an anchor reference, or None when `ref` has neither form.

    `kind` is `code` (`code:<path>::<qualified symbol>`), `text` (`<path>#<section title>`;
    an empty title is the part before the first heading) or `graph` (`<path>#node/<id>` or
    `<path>#edge/<id>`). `source` is the file the caller reads before calling `anchor_status`;
    `node` is the symbol, the section title or the `node/`/`edge/` element, prefix included.
    A `node/`/`edge/` fragment without an id is malformed, not a section title.
    """
    code = parse_code_ref(ref)
    if code is not None:
        return {"kind": "code", "source": code[0], "node": code[1]}
    graph = parse_graph_ref(ref)
    if graph is not None:
        return {"kind": "graph", "source": graph[0], "node": graph[1]}
    text = parse_text_ref(ref)
    if text is not None and text[1] not in ("node/", "edge/"):
        return {"kind": "text", "source": text[0], "node": text[1]}
    return None
