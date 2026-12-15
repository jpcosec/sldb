"""`POST /changes/{propose,apply,undo}` and declared-origin CORS, over a real store."""

from __future__ import annotations

import json
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from sldb.cli.serve.http_server import build_handler
from test_cli_store import _PY_ARGS, _doc_track, _init, _model_add

CREATE = [{"action": "create", "model": "SimpleBook", "name": "new-book", "payload": {"title": "New"}, "path": "new-book.md"}]


def _build_store(tmp_path: Path) -> Path:
    _init(tmp_path)
    _model_add(tmp_path)
    doc = tmp_path / "book.md"
    doc.write_text("# My Book\n", encoding="utf-8")
    _doc_track(tmp_path, doc)
    return tmp_path / ".sldb"


def _serve(store: Path, **kwargs: Any) -> tuple[ThreadingHTTPServer, str]:
    handler = build_handler(str(store), _PY_ARGS[1], cors=False, **kwargs)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def _call(url: str, *, method: str = "GET", payload: Any = None, origin: str | None = None) -> tuple[int, dict[str, Any], dict[str, str]]:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(url, method=method, data=data)
    if payload is not None:
        request.add_header("Content-Type", "application/json")
    if origin is not None:
        request.add_header("Origin", origin)
    try:
        with urlopen(request, timeout=5) as response:
            body = response.read().decode("utf-8")
            return response.status, json.loads(body) if body else {}, dict(response.headers)
    except HTTPError as error:
        body = error.read().decode("utf-8")
        return error.code, json.loads(body) if body else {}, dict(error.headers)


@pytest.fixture
def world(tmp_path: Path):
    store = _build_store(tmp_path)
    server, base_url = _serve(store)
    yield tmp_path, base_url
    server.shutdown()
    server.server_close()


def test_propose_apply_undo_roundtrip_by_http(world) -> None:
    tmp_path, base_url = world
    status, proposed, _ = _call(f"{base_url}/changes/propose", method="POST", payload={"changes": CREATE})
    assert status == 200
    assert proposed["status"] == "accepted"
    assert proposed["version"]
    assert proposed["plan"]
    assert not (tmp_path / "new-book.md").exists()  # propose writes nothing

    status, applied, _ = _call(f"{base_url}/changes/apply", method="POST", payload={"plan": proposed["plan"], "expected_store_hash": proposed["version"]})
    assert status == 200
    assert applied["status"] == "accepted"
    assert applied["version"] != proposed["version"]
    assert (tmp_path / "new-book.md").exists()

    status, undone, _ = _call(f"{base_url}/changes/undo", method="POST", payload={})
    assert status == 200
    assert undone["status"] == "accepted"
    assert not (tmp_path / "new-book.md").exists()


def test_apply_with_stale_version_is_a_conflict_verdict(world) -> None:
    tmp_path, base_url = world
    _, proposed, _ = _call(f"{base_url}/changes/propose", method="POST", payload={"changes": CREATE})
    _call(f"{base_url}/save", method="POST", payload={"doc": "book", "payload": {"title": "Moved On"}})
    status, verdict, _ = _call(f"{base_url}/changes/apply", method="POST", payload={"plan": proposed["plan"], "expected_store_hash": proposed["version"]})
    assert status == 409
    assert verdict["status"] == "conflict"
    assert verdict["reason"]
    assert not (tmp_path / "new-book.md").exists()


def test_propose_invalid_change_is_a_rejected_verdict(world) -> None:
    _, base_url = world
    bad = [{"action": "create", "model": "SimpleBook", "name": "bad", "payload": {}, "path": "bad.md"}]
    status, verdict, _ = _call(f"{base_url}/changes/propose", method="POST", payload={"changes": bad})
    assert status == 422
    assert verdict["status"] == "rejected"
    assert verdict["reason"]


def test_cors_only_for_declared_origins(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, base_url = _serve(store, cors_origins=["https://ok.example"])
    try:
        _, _, headers = _call(f"{base_url}/health", origin="https://ok.example")
        assert headers.get("Access-Control-Allow-Origin") == "https://ok.example"
        _, _, headers = _call(f"{base_url}/health", origin="https://other.example")
        assert "Access-Control-Allow-Origin" not in headers
        status, _, headers = _call(f"{base_url}/changes/propose", method="OPTIONS", origin="https://ok.example")
        assert status == 204
        assert headers.get("Access-Control-Allow-Origin") == "https://ok.example"
    finally:
        server.shutdown()
        server.server_close()


def test_cors_origins_declared_in_store_yaml(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    declaration = store / "store.yaml"
    declaration.write_text(declaration.read_text() + "cors_origins:\n  - https://yaml.example\n")
    server, base_url = _serve(store)
    try:
        _, _, headers = _call(f"{base_url}/health", origin="https://yaml.example")
        assert headers.get("Access-Control-Allow-Origin") == "https://yaml.example"
        _, _, headers = _call(f"{base_url}/health", origin="https://no.example")
        assert "Access-Control-Allow-Origin" not in headers
    finally:
        server.shutdown()
        server.server_close()
