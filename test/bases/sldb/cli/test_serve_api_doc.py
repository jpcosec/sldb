"""GET /api-doc is a Hydra ApiDocumentation generated from the route tables.

Every route in a table is in the document, and every documented GET route without a
template answers on a real server (none is a 404 the dispatch does not know).
"""

from __future__ import annotations

from pathlib import Path
from urllib.error import HTTPError

from sldb.cli.serve.changes_routes import CHANGE_ROUTES
from sldb.cli.serve.edges_routes import EDGE_ROUTES
from sldb.cli.serve.events_routes import EVENT_ROUTES
from sldb.cli.serve.hydra_doc import HYDRA
from sldb.cli.serve.views_routes import VIEW_ROUTES
from test_serve import _build_store, _request_json, _serve, _stop


def _links(doc: dict) -> dict[str, dict]:
    [entry] = doc["hydra:supportedClass"]
    return {p["hydra:property"]["hydra:title"]: p["hydra:property"] for p in entry["hydra:supportedProperty"]}


def _status(url: str) -> int:
    try:
        return _request_json(url)[0]
    except HTTPError as exc:  # a missing param is 400: the route exists
        return exc.code


def test_the_api_doc_lists_every_route_of_the_tables_and_each_answers(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base = _serve(store)
    try:
        status, doc = _request_json(f"{base}/api-doc")
        assert status == 200 and doc["@type"] == "hydra:ApiDocumentation" and doc["@context"]["hydra"] == HYDRA
        links = _links(doc)
        assert set(links) == {*EDGE_ROUTES, *VIEW_ROUTES, *CHANGE_ROUTES, *EVENT_ROUTES}
        assert all(link["hydra:description"] for link in links.values())
        assert links["/views/{name}"]["@type"] == "hydra:TemplatedLink" and links["/views/{name}"]["hydra:template"] == "/views/{name}"
        assert {link["hydra:supportedOperation"][0]["hydra:method"] for path, link in links.items() if path.startswith("/changes/")} == {"POST"}
        plain = [path for path, link in links.items() if link["@type"] == "hydra:Link" and link["hydra:supportedOperation"][0]["hydra:method"] == "GET" and path != "/events/stream"]
        assert [path for path in plain if _status(f"{base}{path}") == 404] == []
    finally:
        _stop(server, thread)
