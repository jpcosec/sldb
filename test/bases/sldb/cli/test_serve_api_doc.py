"""GET /api-doc is a Hydra ApiDocumentation generated from the route tables.

Every route a table or the dispatch names is in the document, and every documented
GET route without a template answers on a real server (none is a 404 the dispatch does not know).
"""

from __future__ import annotations

import ast
import re
from pathlib import Path
from urllib.error import HTTPError

import sldb.cli.serve as serve_package
from sldb.cli.serve.changes_routes import CHANGE_ROUTES
from sldb.cli.serve.docs_routes import _ACTION_ROUTES
from sldb.cli.serve.document_routes import DOCUMENT_ROUTES
from sldb.cli.serve.edges_routes import EDGE_ROUTES
from sldb.cli.serve.events_routes import EVENT_ROUTES
from sldb.cli.serve.graph_routes import GRAPH_ROUTES
from sldb.cli.serve.hydra_doc import HYDRA, documented_routes
from sldb.cli.serve.models_routes import _GET_ROUTES, _POST_ROUTES
from sldb.cli.serve.notations_routes import _NOTATION_ROUTES, _VIEW_ROUTES as PROJECTION_ROUTES
from sldb.cli.serve.project_graph_routes import PROJECT_GRAPH_ROUTES
from sldb.cli.serve.views_routes import VIEW_ROUTES
from test_serve import _build_store, _request_json, _serve, _stop

DOC_MODULES = {"hydra_doc.py", "route_docs_get.py", "route_docs_post.py"}
ROUTE_LITERAL = re.compile(r"^/[a-z][a-z-]*(/[a-z][a-z-]*)*$")


def _links(doc: dict) -> dict[tuple[str, str], dict]:
    [entry] = doc["hydra:supportedClass"]
    props = [p["hydra:property"] for p in entry["hydra:supportedProperty"]]
    return {(p["hydra:supportedOperation"][0]["hydra:method"], p["hydra:title"]): p for p in props}


def _status(url: str) -> int:
    try:
        return _request_json(url)[0]
    except HTTPError as exc:  # a missing param is 400: the route exists
        return exc.code


def _dispatched() -> set[tuple[str, str]]:
    tables = {"GET": [*DOCUMENT_ROUTES, *GRAPH_ROUTES, *PROJECT_GRAPH_ROUTES, *_GET_ROUTES, *EDGE_ROUTES, *VIEW_ROUTES, *EVENT_ROUTES],
              "POST": [*_ACTION_ROUTES, *_POST_ROUTES, *CHANGE_ROUTES]}
    pairs = {(method, path) for method, paths in tables.items() for path in paths}
    return pairs | {key for key in [*_NOTATION_ROUTES, *PROJECTION_ROUTES]}


def _route_literals() -> set[str]:
    """Every route-shaped string the dispatch modules compare or key by."""
    found: set[str] = set()
    for file in Path(serve_package.__file__).parent.glob("*.py"):
        if file.name not in DOC_MODULES:
            found |= {n.value for n in ast.walk(ast.parse(file.read_text())) if isinstance(n, ast.Constant) and isinstance(n.value, str) and ROUTE_LITERAL.match(n.value)}
    return found


def test_every_dispatched_route_is_documented() -> None:
    documented = {(method, path) for method, path, _ in documented_routes()}
    assert sorted(_dispatched() - documented) == []


def test_every_route_the_dispatch_names_is_documented() -> None:
    paths = {path for _, path, _ in documented_routes()}
    bare = {path.split("/{")[0] for path in paths}
    assert sorted(route for route in _route_literals() if route not in paths and route not in bare) == []


def test_the_api_doc_lists_every_route_and_each_answers(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base = _serve(store)
    try:
        status, doc = _request_json(f"{base}/api-doc")
        assert status == 200 and doc["@type"] == "hydra:ApiDocumentation" and doc["@context"]["hydra"] == HYDRA
        links = _links(doc)
        assert set(links) == {(method, path) for method, path, _ in documented_routes()} and len(links) > 60
        assert all(link["hydra:description"] for link in links.values())
        assert links[("GET", "/views/{name}")]["@type"] == "hydra:TemplatedLink" and links[("GET", "/views/{name}")]["hydra:template"] == "/views/{name}"
        assert {link["hydra:supportedOperation"][0]["hydra:method"] for (_, path), link in links.items() if path.startswith("/changes/")} == {"POST"}
        plain = [path for (method, path), link in links.items() if link["@type"] == "hydra:Link" and method == "GET" and path != "/events/stream"]
        assert [path for path in plain if _status(f"{base}{path}") == 404] == []
    finally:
        _stop(server, thread)
