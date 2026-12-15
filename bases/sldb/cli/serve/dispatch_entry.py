"""Entrance to `sldb serve` routing: one fresh operation per request, GET or POST, and OPTIONS."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from sldb.cli.serve.cors import CorsSetting, allowed_origin
from sldb.cli.serve.responses import send_common_headers, send_json
from sldb.cli.serve.routes import dispatch_get, dispatch_post
from sldb.store.documents_hash import new_operation as new_documents_hash_operation
from sldb.store.runtime_cache_signature import new_operation as new_runtime_operation


def dispatch(
    handler: BaseHTTPRequestHandler,
    method: str,
    store_path: Path,
    project_root: Path,
    pythonpath: str,
) -> tuple[dict[str, Any], int]:
    """One HTTP request is one operation over the store, as each CLI command is: starting a
    fresh operation forces the runtime signature to re-sweep the document leaves and the
    roster cache to re-validate against the index, so a document added, changed or removed by
    another process since the last request is seen without restarting. Writes still open
    their own operation through the API, as before."""
    new_runtime_operation(store_path)
    new_documents_hash_operation(store_path)
    route = urlparse(handler.path).path
    if method == "GET":
        return dispatch_get(handler, route, store_path, project_root, pythonpath)
    if method == "POST":
        return dispatch_post(handler, route, store_path, project_root, pythonpath)
    return {"ok": False, "error": "Method not allowed"}, 405


def handle_options(handler: BaseHTTPRequestHandler, cors: CorsSetting) -> None:
    if allowed_origin(handler, cors) is None:
        send_json(handler, 404, {"ok": False, "error": "CORS disabled"}, cors)
        return
    handler.send_response(204)
    send_common_headers(handler, 0, cors)
    handler.end_headers()
