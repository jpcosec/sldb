"""HTTP transport of `sldb serve`: one handler bound to the real store.

`build_handler` resolves the store once and hands it to every request; reads and
writes go through `sldb.cli.serve.routes`, so the server never reimplements
store logic. Auth is optional (see `sldb.cli.serve.auth`): with no token every
request passes as before; with a token, GET/POST must present
`Authorization: Bearer <token>`, while OPTIONS (the CORS preflight) stays exempt.
"""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from sldb.api.stores.store_context import get_store_context
from sldb.cli.serve.auth import is_authorized
from sldb.cli.serve.cors import CorsSetting, resolve_cors_origins
from sldb.cli.serve.responses import send_json
from sldb.cli.serve.dispatch_entry import dispatch, handle_options
from sldb.cli.serve.events_routes import stream_events
from sldb.cli.serve.routes import is_events_stream_route


def build_handler(store_arg: str | None, pythonpath: str | None, cors: CorsSetting = False, token: str | None = None, cors_origins: CorsSetting = None) -> type[BaseHTTPRequestHandler]:
    store_path, project_root = get_store_context(store_arg)
    pythonpath = pythonpath or str(project_root)
    attrs = _handler_attrs(store_path, project_root, pythonpath, _declared_origins(store_path, cors, cors_origins), token)
    return type("SLDBServeHandler", (SLDBHTTPRequestHandler,), attrs)


def _declared_origins(store_path: Path, cors: CorsSetting, cors_origins: CorsSetting) -> tuple[str, ...]:
    """`cors` as legacy `True` or as origins, plus `--cors-origin`, plus `store.yaml`'s."""
    explicit = cors_origins if cors_origins is not None else cors if not isinstance(cors, bool) else None
    return resolve_cors_origins(store_path, explicit, legacy=cors is True)


class SLDBHTTPRequestHandler(BaseHTTPRequestHandler):
    store_path = Path(".")
    project_root = Path(".")
    pythonpath = "."
    cors: CorsSetting = False
    cors_origins: CorsSetting = False
    change_plans: dict[str, Any] = {}
    auth_token: str | None = None

    def do_GET(self) -> None:
        _handle(self, "GET")

    def do_POST(self) -> None:
        _handle(self, "POST")

    def do_OPTIONS(self) -> None:
        handle_options(self, self.cors)

    def log_message(self, format: str, *args: Any) -> None:
        return


def _handler_attrs(store_path: Path, project_root: Path, pythonpath: str, cors: tuple[str, ...], token: str | None) -> dict[str, Any]:
    return {
        "store_path": store_path,
        "project_root": project_root,
        "pythonpath": pythonpath,
        "cors": cors,
        "cors_origins": cors,
        "change_plans": {},
        "auth_token": token,
    }


def _handle(handler: SLDBHTTPRequestHandler, method: str) -> None:
    if not is_authorized(handler, handler.auth_token):
        send_json(handler, 401, {"ok": False, "error": "unauthorized"}, handler.cors)
        return
    if method == "GET" and is_events_stream_route(urlparse(handler.path).path):
        stream_events(handler, handler.store_path)  # SSE: a long-lived stream, not one payload
        return
    _dispatch_and_send(handler, method)


def _dispatch_and_send(handler: SLDBHTTPRequestHandler, method: str) -> None:
    """Send what `dispatch` answers: `(payload, status)`, or `(payload, status, headers)` when
    a route adds response headers (`GET /views/<name>` and its `ETag`)."""
    try:
        payload, status, *extra = dispatch(handler, method, handler.store_path, handler.project_root, handler.pythonpath)
    except SystemExit as exc:
        send_json(handler, 400, {"ok": False, "error": str(exc)}, handler.cors)
        return
    except Exception as exc:  # pragma: no cover
        send_json(handler, 500, {"ok": False, "error": str(exc)}, handler.cors)
        return
    send_json(handler, status, payload, handler.cors, extra[0] if extra else None)
