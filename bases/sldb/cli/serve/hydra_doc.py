"""GET /api-doc: the server's routes as a Hydra `ApiDocumentation` (W3C Hydra Core, JSON-LD).

Generated from the route tables (`EDGE_ROUTES`, `CHANGE_ROUTES`, `VIEW_ROUTES`,
`EVENT_ROUTES`, `GET_ROUTE_DOCS`, `POST_ROUTE_DOCS`), never kept apart: a route added to a table is documented.
Each route is a `hydra:Link` (or a `hydra:TemplatedLink` with its `hydra:template`) of the
entry point, with one `hydra:Operation` naming its method.
"""

from __future__ import annotations

from typing import Any

from sldb.cli.serve.changes_routes import CHANGE_DOCS, CHANGE_ROUTES
from sldb.cli.serve.edges_routes import EDGE_ROUTES
from sldb.cli.serve.events_routes import EVENT_ROUTES
from sldb.cli.serve.route_docs_get import GET_ROUTE_DOCS
from sldb.cli.serve.route_docs_post import POST_ROUTE_DOCS
from sldb.cli.serve.views_routes import VIEW_ROUTES

HYDRA = "http://www.w3.org/ns/hydra/core#"


def documented_routes() -> list[tuple[str, str, str]]:
    """`(method, path, description)` of every documented route, in table order."""
    edges = [("GET", path, (handler.__doc__ or "").strip().split("\n")[0]) for path, handler in EDGE_ROUTES.items()]
    views = [("GET", path, text) for path, text in VIEW_ROUTES.items()]
    changes = [("POST", path, CHANGE_DOCS[path]) for path in CHANGE_ROUTES]
    events = [("GET", path, text) for path, text in EVENT_ROUTES.items()]
    others = [(method, path, text) for (method, path), text in {**GET_ROUTE_DOCS, **POST_ROUTE_DOCS}.items()]
    return edges + views + changes + events + others


def api_documentation() -> dict[str, Any]:
    """The `hydra:ApiDocumentation` of `documented_routes`."""
    links = [_link(method, path, text) for method, path, text in documented_routes()]
    entry = {"@id": "sldb:EntryPoint", "@type": "hydra:Class", "hydra:title": "EntryPoint",
             "hydra:supportedProperty": [{"@type": "hydra:SupportedProperty", "hydra:property": link} for link in links]}
    return {"@context": {"hydra": HYDRA, "sldb": "/api-doc#"}, "@id": "/api-doc", "@type": "hydra:ApiDocumentation",
            "hydra:title": "sldb serve", "hydra:entrypoint": "/", "hydra:supportedClass": [entry]}


def _link(method: str, path: str, text: str) -> dict[str, Any]:
    templated = "{" in path
    link = {"@id": f"sldb:{method}{path}", "@type": "hydra:TemplatedLink" if templated else "hydra:Link",
            "hydra:title": path, "hydra:description": text,
            "hydra:supportedOperation": [{"@type": "hydra:Operation", "hydra:method": method}]}
    return {**link, "hydra:template": path} if templated else link
