"""GET /events (JSON poll) and GET /events/stream (SSE) over `sldb.api.events`.

`?desde=<cursor>` resumes a poll; `?suscripcion=<name>` keeps only what a declared
subscription takes. The stream starts from `?desde=` or the `Last-Event-ID` header,
pushes each new event as an SSE frame whose `id:` is the cursor that resumes after
it, and sends a `: heartbeat` comment whenever a poll finds nothing new.
"""

from __future__ import annotations

import json
import time
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any

from sldb.stores.events import events
from sldb.cli.serve.params import query_params
from sldb.cli.serve.responses import handle_cors_headers, send_json
from sldb.core.exceptions import SLDBError
from sldb.store.documents_hash import new_operation as new_documents_hash_operation
from sldb.store.runtime_cache_signature import new_operation as new_runtime_operation

_POLL_SECONDS = 0.5
EVENT_ROUTES = {"/events": "Events since `?desde=<cursor>`, oldest first, as `{events, cursor}`; `?suscripcion=` keeps what a subscription takes.",
                "/events/stream": "The same events as a server-sent stream; resumes from `?desde=` or `Last-Event-ID`."}


def dispatch_events(handler: BaseHTTPRequestHandler, store_path: Path) -> tuple[dict[str, Any], int]:
    params = query_params(handler)
    try:
        return events(store_path, desde=params.get("desde"), suscripcion=params.get("suscripcion") or None), 200
    except SLDBError as exc:
        return {"ok": False, "error": str(exc)}, 400


def stream_events(handler: BaseHTTPRequestHandler, store_path: Path) -> None:
    params = query_params(handler)
    desde = params.get("desde") or handler.headers.get("Last-Event-ID")
    try:
        batch = _poll(store_path, desde, params.get("suscripcion") or None)
    except SLDBError as exc:
        send_json(handler, 400, {"ok": False, "error": str(exc)}, getattr(handler, "cors", False))
        return
    _send_stream_headers(handler)
    _pump(handler, store_path, batch, params.get("suscripcion") or None)


def _poll(store_path: Path, desde: str | None, suscripcion: str | None) -> dict[str, Any]:
    new_runtime_operation(store_path)
    new_documents_hash_operation(store_path)
    return events(store_path, desde=desde, suscripcion=suscripcion)


def _pump(handler: BaseHTTPRequestHandler, store_path: Path, batch: dict[str, Any], suscripcion: str | None) -> None:
    interval = float(getattr(handler, "events_poll_interval", _POLL_SECONDS) or _POLL_SECONDS)
    try:
        while True:
            if not _emit(handler, batch):
                _write(handler, ": heartbeat\n\n")
            batch = _poll(store_path, batch["cursor"], suscripcion)
            time.sleep(interval)
    except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
        return


def _emit(handler: BaseHTTPRequestHandler, batch: dict[str, Any]) -> bool:
    for event in batch["events"]:
        _write(handler, _frame(event, batch["cursor"]))
    return bool(batch["events"])


def _frame(event: dict[str, Any], cursor: str) -> str:
    data = json.dumps(event, ensure_ascii=False)
    return f"id: {cursor}\nevent: {event['type']}\ndata: {data}\n\n"


def _send_stream_headers(handler: BaseHTTPRequestHandler) -> None:
    handler.send_response(200)
    handler.send_header("Content-Type", "text/event-stream; charset=utf-8")
    handler.send_header("Cache-Control", "no-cache")
    if getattr(handler, "cors", False):
        handle_cors_headers(handler, getattr(handler, "cors", False))
    handler.end_headers()


def _write(handler: BaseHTTPRequestHandler, text: str) -> None:
    handler.wfile.write(text.encode("utf-8"))
    handler.wfile.flush()
