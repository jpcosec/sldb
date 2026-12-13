"""GET /anchors/<nombre>: las líneas del fragmento de un CodeAnchorDoc y su estado.

El store temporal lleva un único ``CodeAnchorDoc`` sobre una función de un
``.py`` del proyecto (el mismo montaje que ``tests/api/test_anchors.py``):
intact con sus líneas y contexto, ``changed`` tras editar el fragmento,
404 para un ancla inexistente y ``lost`` sin líneas si el archivo desaparece.
"""

from __future__ import annotations

import json
import sys
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

import sldb.api as api
from sldb.api.anchors import record_anchor, write_anchor
from sldb.cli.serve.http_server import build_handler
from sldb.code.runtime import available

pytestmark = pytest.mark.skipif(not available(), reason="tree-sitter runtime not installed (extra [code])")

CODE = '# header\n\n\ndef free(a):\n    """Free doc."""\n    return a\n\n\ndef other():\n    return 0\n'
REF = "code:src/x.py::free"


@pytest.fixture
def world(tmp_path):
    root = tmp_path / "repo"
    (root / "src").mkdir(parents=True)
    (root / "src" / "x.py").write_text(CODE, encoding="utf-8")
    store = api.init_store(root).store_path
    api.add_model(store, "sldb.models.code_anchor_doc:CodeAnchorDoc")
    write_anchor(store, None, root / "anchors" / "free.md", record_anchor(root, REF), "free returns its argument")
    yield root, store
    for name in [m for m in sys.modules if m.startswith("tmpdocs")]:
        del sys.modules[name]


def _request_json(url: str, *, expected_error: int | None = None, method: str = "GET", body: dict | None = None, token: str | None = None) -> tuple[int, dict]:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if data else {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urlopen(Request(url, method=method, data=data, headers=headers), timeout=5) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if expected_error != exc.code:
            raise
        return exc.code, json.loads(exc.read().decode("utf-8"))


@pytest.fixture
def served(world):
    _root, store = world
    handler = build_handler(str(store), None, cors=False)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_anchor_route_intact_with_fragment_lines_and_context(served):
    status, body = _request_json(f"{served}/anchors/free?context=1")
    assert status == 200
    assert body["path"] == "src/x.py"
    assert body["start_line"] == 4
    assert body["end_line"] == 6
    assert body["state"] == "intact"
    assert body["lines"] == [
        {"n": 3, "text": "", "in_fragment": False},
        {"n": 4, "text": "def free(a):", "in_fragment": True},
        {"n": 5, "text": '    """Free doc."""', "in_fragment": True},
        {"n": 6, "text": "    return a", "in_fragment": True},
        {"n": 7, "text": "", "in_fragment": False},
    ]


def test_anchor_route_default_context_is_three(served):
    status, body = _request_json(f"{served}/anchors/free")
    assert status == 200
    assert [line["n"] for line in body["lines"]] == [1, 2, 3, 4, 5, 6, 7, 8, 9]
    assert [line["in_fragment"] for line in body["lines"]] == [False] * 3 + [True] * 3 + [False] * 3


def test_anchor_route_changed_after_editing_the_fragment(world, served):
    root, _store = world
    path = root / "src" / "x.py"
    path.write_text(CODE.replace("return a", "return a + 1"), encoding="utf-8")

    status, body = _request_json(f"{served}/anchors/free?context=0")
    assert status == 200
    assert body["state"] == "changed"
    assert body["lines"][-1] == {"n": 6, "text": "    return a + 1", "in_fragment": True}


def test_anchor_route_unknown_anchor_is_404(served):
    status, body = _request_json(f"{served}/anchors/no-such-anchor", expected_error=404)
    assert status == 404
    assert body["ok"] is False
    assert "Unknown route" not in body["error"]


def test_anchor_route_missing_file_is_lost_with_no_lines(world, served):
    root, _store = world
    (root / "src" / "x.py").unlink()

    status, body = _request_json(f"{served}/anchors/free")
    assert status == 200
    assert body["path"] == "src/x.py"
    assert body["state"] == "lost"
    assert body["lines"] == []
    assert body["start_line"] is None
    assert body["end_line"] is None


def test_anchor_route_post_writes_an_anchor_and_reads_back_intact(served):
    status, body = _request_json(f"{served}/anchors", method="POST", body={"ref": "code:src/x.py::other", "claim": "other returns 0", "path": "anchors/other.md", "name": "other"})
    assert status == 200
    assert body == {"ok": True, "name": "other", "path": "anchors/other.md", "ref": "code:src/x.py::other", "state": "intact"}
    status, read = _request_json(f"{served}/anchors/other?context=0")
    assert status == 200
    assert read["state"] == "intact"
    assert read["lines"] == [{"n": 9, "text": "def other():", "in_fragment": True}, {"n": 10, "text": "    return 0", "in_fragment": True}]


def test_anchor_route_post_rejects_a_bad_body_and_an_unknown_symbol(served):
    status, body = _request_json(f"{served}/anchors", method="POST", expected_error=400, body={"ref": REF, "path": "anchors/x.md"})
    assert status == 400 and body["ok"] is False
    status, body = _request_json(f"{served}/anchors", method="POST", expected_error=400, body={"ref": "code:src/x.py::nope", "claim": "nope", "path": "anchors/nope.md"})
    assert status == 400 and body["ok"] is False
    status, body = _request_json(f"{served}/anchors", method="POST", expected_error=400, body={"ref": REF, "claim": "escapes", "path": "../outside.md"})
    assert status == 400 and body["ok"] is False


def test_anchor_route_list_reports_each_anchors_state(served, world):
    status, body = _request_json(f"{served}/anchors")
    assert status == 200
    assert [(a["document"], a["source"], a["state"]) for a in body["anchors"]] == [("free", "src/x.py", "intact")]
    root, _store = world
    (root / "src" / "x.py").write_text(CODE.replace("return a", "return a + 1"), encoding="utf-8")
    status, body = _request_json(f"{served}/anchors")
    assert status == 200
    assert body["anchors"][0]["state"] == "changed"
    assert body["anchors"][0]["changed"] == ["body"]


def test_anchor_route_coverage_groups_anchors_by_source(served, world):
    status, body = _request_json(f"{served}/anchors/coverage")
    assert status == 200
    assert body == {"sources": [{"source": "src/x.py", "total": 1, "by_state": {"intact": 1}}], "total": 1}
    root, _store = world
    (root / "src" / "x.py").write_text(CODE.replace("return a", "return a + 1"), encoding="utf-8")
    status, body = _request_json(f"{served}/anchors/coverage")
    assert status == 200
    assert body["sources"] == [{"source": "src/x.py", "total": 1, "by_state": {"changed": 1}}]


def test_anchor_routes_require_the_same_auth_as_the_rest(world):
    _root, store = world
    handler = build_handler(str(store), None, cors=False, token="sekret")
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        status, body = _request_json(f"{base}/anchors", method="POST", expected_error=401, body={"ref": REF, "claim": "x", "path": "anchors/x.md"})
        assert status == 401 and body == {"ok": False, "error": "unauthorized"}
        status, body = _request_json(f"{base}/anchors", token="sekret")
        assert status == 200 and body["anchors"]
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_anchor_route_rejects_a_path_outside_the_project_root(world, served, tmp_path):
    root, store = world
    outside = tmp_path / "outside.py"
    outside.write_text("def free(a):\n    return a\n", encoding="utf-8")
    block = {**record_anchor(root, REF), "ref": "code:../outside.py::free"}
    write_anchor(store, None, root / "anchors" / "escape.md", block, "escapes")

    status, body = _request_json(f"{served}/anchors/escape", expected_error=400)
    assert status == 400
    assert body["ok"] is False


def test_resolve_selection_by_post_and_get(served):
    selection = {"start_line": 6, "start_column": 4, "end_line": 6, "end_column": 10}
    status, body = _request_json(f"{served}/anchors/resolve-selection", method="POST", body={"path": "src/x.py", "selection": selection})
    assert status == 200 and body["ok"] is True
    assert body["ref"] == REF and body["kind"] == "function" and body["quote"] == "return"
    assert [c["kind"] for c in body["containers"]] == ["module"]
    assert body["annotation"]["target"]["selector"][0]["exact"] == "return"
    query = "path=src/x.py&start_line=6&start_column=4&end_line=6&end_column=10"
    status, got = _request_json(f"{served}/anchors/resolve-selection?{query}")
    assert status == 200 and got["ref"] == REF and got["quote"] == "return"
    status, bad = _request_json(f"{served}/anchors/resolve-selection", method="POST", expected_error=400, body={"path": "../x.py", "selection": selection})
    assert status == 400 and bad["ok"] is False


def test_anchor_post_by_selection_keeps_the_quote_and_rerecords_intact(world, served):
    selection = {"start_line": 10, "start_column": 4, "end_line": 10, "end_column": 10}
    body_req = {"source": "src/x.py", "selection": selection, "claim": "other returns 0", "path": "anchors/other.md", "name": "other"}
    status, body = _request_json(f"{served}/anchors", method="POST", body=body_req)
    assert status == 200
    assert body["ref"] == "code:src/x.py::other" and body["state"] == "intact"
    assert body["quote"] == "return" and body["selection"]["quote"] == "return"
    assert body["annotation"]["target"]["selector"][0]["exact"] == "return"
    root, _store = world
    (root / "src" / "x.py").write_text(CODE.replace("return 0", "return 1"), encoding="utf-8")
    status, body = _request_json(f"{served}/anchors", method="POST", body=body_req)
    assert status == 200 and body["state"] == "intact" and body["ref"] == "code:src/x.py::other"
    status, read = _request_json(f"{served}/anchors/other?context=0")
    assert status == 200 and read["state"] == "intact"
