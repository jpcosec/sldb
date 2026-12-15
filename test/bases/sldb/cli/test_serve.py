from __future__ import annotations

import json
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

import pytest

import sldb.api as api
from sldb.stores.documents import transaction_ops
from sldb.cli import main as cli_main
from sldb.cli.serve.http_server import build_handler
from sldb.models.provenance_block import strip_block
from sldb.store.io import load_store_index
from sldb.store.io.shards import load_document_shard
from sldb.store.layout import documents_shard_path
from test_project_graph import declared_project, project, tracked_project  # noqa: F401 - fixtures
from test_views import world as view_world  # noqa: F401 - fixture
from test_referrers import reference_world  # noqa: F401 - fixture
from test_cli_store import _PY_ARGS, _REF, _SETUP_REF, _STORE_ARGS, _doc_track, _init, _model_add


JSON_HEADERS = {"Content-Type": "application/json"}


def _hash_d(payload: dict) -> str:
    """The version a client sees: sha256 of the payload JSON, sorted keys (== store hash_d)."""
    import hashlib
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def test_serve_endpoints_use_real_store(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    pythonpath = _PY_ARGS[1]
    handler = build_handler(str(store), pythonpath, cors=False)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_address[1]}"

    try:
        health_status, health = _request_json(f"{base_url}/health")
        assert health_status == 200
        # /health reports the store's verdict, not merely that the process answered
        assert health == {"status": "ok", "findings": [], "action": None}

        schema_status, schema = _request_json(f"{base_url}/schema")
        assert schema_status == 200
        assert schema["models"] == [
            {
                "id": "SimpleBook",
                "model_ref": _REF,
                "fields": [
                    {"name": "title", "kind": "string", "required": True, "description": "Book title."}
                ],
                "containment": {},
                "references": [],
                "semantics": {"representation": ["markdown"], "source": ["document", "markdown"]},
                "template": "# ⸢rev•title⸥",
                "path_pattern": "",
                "cardinality": "many",
            }
        ]

        graph_status, graph = _request_json(f"{base_url}/graph")
        assert graph_status == 200
        assert graph["documents"] == [
            {
                "id": "book",
                "model_name": "SimpleBook",
                "path": "book.md",
                "version": _hash_d({"title": "My Book"}),
                "payload": {"title": "My Book"},
                "semantic_tags": ["representation.markdown", "source.document.markdown"],
                "provenance": {"by": "agent", "at": 0, "via": None, "authority": "generated", "from": [], "declared": False},
            }
        ]

        save_status, save = _request_json(
            f"{base_url}/save",
            method="POST",
            payload={"doc": "book", "payload": {"title": "Updated Title"}},
        )
        assert save_status == 200
        assert save == {"ok": True, "doc": "book"}

        graph_after_status, graph_after = _request_json(f"{base_url}/graph")
        assert graph_after_status == 200
        assert graph_after["documents"][0]["payload"] == {"title": "Updated Title"}
        assert graph_after["documents"][0]["version"] == _hash_d({"title": "Updated Title"})
        assert graph_after["documents"][0]["version"] != graph["documents"][0]["version"]
        assert strip_block((tmp_path / "book.md").read_text(encoding="utf-8")) == "# Updated Title\n"

        missing_status, missing = _request_json(
            f"{base_url}/save",
            method="POST",
            payload={"doc": "missing", "payload": {"title": "Nope"}},
            expected_error=404,
        )
        assert missing_status == 404
        assert missing == {"ok": False, "error": "Unknown doc: missing"}
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_edges_endpoints_use_real_api(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    handler = build_handler(str(store), _PY_ARGS[1], cors=False)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_address[1]}"

    try:
        status, edges = _request_json(f"{base_url}/edges?from=SimpleBook:book")
        assert status == 200
        assert {edge["relation"] for edge in edges["edges"]} == {"has_section", "tagged_as"}

        status, incoming = _request_json(f"{base_url}/edges?to=SimpleBook:book")
        assert status == 200
        assert [edge["relation"] for edge in incoming["edges"]] == ["has_document"]

        status, filtered = _request_json(f"{base_url}/edges?from=SimpleBook:book&relation=tagged_as")
        assert status == 200
        assert {edge["relation"] for edge in filtered["edges"]} == {"tagged_as"}

        status, node = _request_json(f"{base_url}/edges/node?id=SimpleBook:book")
        assert status == 200
        assert node["node"]["node_type"] == "SimpleBook"

        status, nodes = _request_json(f"{base_url}/edges/nodes?type=sldb_model")
        assert status == 200
        assert [(node["id"], node["node_type"]) for node in nodes["nodes"]] == [("sldb://model/SimpleBook", "sldb_model")]

        status, missing = _request_json(f"{base_url}/edges?from=", expected_error=400)
        assert status == 400
        assert missing == {"ok": False, "error": "Missing parameter: expected 'from' or 'to'"}

        status, unknown = _request_json(f"{base_url}/edges/node?id=nope", expected_error=404)
        assert status == 404
        assert unknown == {"ok": False, "error": "Unknown node: nope"}
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_graph_endpoints_use_real_api(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    handler = build_handler(str(store), _PY_ARGS[1], cors=False)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_address[1]}"

    try:
        status, cycles = _request_json(f"{base_url}/graph/cycles")
        assert status == 200
        assert cycles == {"cycles": []}

        status, components = _request_json(f"{base_url}/graph/components")
        assert status == 200
        assert "sldb://document/SimpleBook:book" in components["components"][0]

        pytest.importorskip("scipy", reason="the `graph` extra (scipy) is not installed")
        status, central = _request_json(f"{base_url}/graph/central?limit=5")
        assert status == 200
        assert len(central["central"]) == 5
        assert all(sorted(item) == ["node", "score"] for item in central["central"])

        status, isolated = _request_json(f"{base_url}/graph/isolated")
        assert status == 200
        assert isolated == {"isolated": []}

        status, neighborhood = _request_json(f"{base_url}/graph/neighborhood?node=SimpleBook:book")
        assert status == 200
        assert "sldb://section/SimpleBook:book#my-book" in neighborhood["nodes"]

        status, path = _request_json(f"{base_url}/graph/path?source=sldb://model/SimpleBook&target=sldb://section/SimpleBook:book%23my-book")
        assert status == 200
        assert path["path"][0] == "sldb://model/SimpleBook"

        status, missing = _request_json(f"{base_url}/graph/neighborhood", expected_error=400)
        assert status == 400
        assert missing["ok"] is False
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_batch_save_create_update_delete(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    _track_other(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/save", method="POST", payload={"changes": [
            {"id": "book", "action": "update", "model": "SimpleBook", "payload": {"title": "Batch Updated"}, "expected": {"title": "My Book"}},
            {"id": "other", "action": "delete", "expected": {"title": "Other Book"}},
            {"id": "book2", "action": "create", "model": "SimpleBook", "payload": {"title": "Batch New"}},
        ]})
        assert status == 200
        # create applied before update before delete, regardless of request order
        assert body == {"ok": True, "saved": ["book2", "book", "other"]}
        _, graph = _request_json(f"{base_url}/graph")
        ids = [doc["id"] for doc in graph["documents"]]
        assert "other" not in ids
        book = next(doc for doc in graph["documents"] if doc["id"] == "book")
        assert book["payload"] == {"title": "Batch Updated"}
        assert next(doc for doc in graph["documents"] if doc["id"] == "book2")["model_name"] == "SimpleBook"
        assert strip_block((tmp_path / "book2.md").read_text(encoding="utf-8")) == "# Batch New\n"
        # delete borra el archivo, no solo lo destrackea: si no, el proximo track resucita el documento
        assert not (tmp_path / "other.md").exists()
    finally:
        _stop(server, thread)


def test_batch_save_stale_expected_conflict(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/save", method="POST", payload={"changes": [
            {"id": "book", "action": "update", "model": "SimpleBook", "payload": {"title": "X"}, "expected": {"title": "OLD"}},
        ]}, expected_error=409)
        assert status == 409
        assert body == {"ok": False, "error": "book cambió en SLDB. Recarga para evitar sobrescribirlo."}
        _, graph = _request_json(f"{base_url}/graph")
        assert next(doc for doc in graph["documents"] if doc["id"] == "book")["payload"] == {"title": "My Book"}
    finally:
        _stop(server, thread)


def test_batch_save_duplicate_create_rejected(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/save", method="POST", payload={"changes": [
            {"id": "book", "action": "create", "model": "SimpleBook", "payload": {"title": "Nope"}},
        ]}, expected_error=409)
        assert status == 409
        assert body == {"ok": False, "error": "Ya existe el documento book."}
        (tmp_path / "taken.md").write_text("# Taken\n", encoding="utf-8")
        status, body = _request_json(f"{base_url}/save", method="POST", payload={"changes": [
            {"id": "taken", "action": "create", "model": "SimpleBook", "payload": {"title": "Nope"}},
        ]}, expected_error=409)
        assert status == 409
        assert body == {"ok": False, "error": "El archivo de taken ya existe; elige otro ID."}
    finally:
        _stop(server, thread)


def test_batch_save_invalid_payload_422(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/save", method="POST", payload={"changes": [
            {"id": "bad", "action": "create", "model": "SimpleBook", "payload": {"title": 123}},
        ]}, expected_error=422)
        assert status == 422
        assert body["ok"] is False
        assert "validation error" in body["error"]
        assert not (tmp_path / "bad.md").exists()
    finally:
        _stop(server, thread)


def test_batch_save_partial_failure_rolls_back(tmp_path: Path, monkeypatch: Any) -> None:
    """DA2: a failure halfway through a batch leaves nothing saved (500, `rolled_back: true`),
    not the ids completed so far."""
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    before = _project_files(tmp_path)
    calls = {"n": 0}
    real_create = transaction_ops.create_document

    def flaky(store: Path, model: str, path: Path, payload: dict, *args: Any, **kw: Any) -> Any:
        calls["n"] += 1
        if calls["n"] == 2:
            raise RuntimeError("boom")
        return real_create(store, model, path, payload, *args, **kw)

    monkeypatch.setattr(transaction_ops, "create_document", flaky)
    try:
        status, body = _request_json(f"{base_url}/save", method="POST", payload={"changes": [
            {"id": "c1", "action": "create", "model": "SimpleBook", "payload": {"title": "1"}},
            {"id": "c2", "action": "create", "model": "SimpleBook", "payload": {"title": "2"}},
            {"id": "c3", "action": "create", "model": "SimpleBook", "payload": {"title": "3"}},
        ]}, expected_error=500)
        assert status == 500
        assert body == {"ok": False, "error": "No se completó el guardado: boom", "rolled_back": True}
        assert not (tmp_path / "c1.md").exists() and not (tmp_path / "c3.md").exists()
        assert _project_files(tmp_path) == before
        status, check = _request_json(f"{base_url}/stores/check")
        assert status == 200 and check["ok"] is True
    finally:
        _stop(server, thread)


def test_batch_save_stale_source_hash_conflict(tmp_path: Path) -> None:
    """`expected_source_hash` is the guard a client that holds the entry's hash sends instead of
    the whole payload; a stale one is the same 409 as a stale `expected`."""
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/save", method="POST", payload={"changes": [
            {"id": "book", "action": "update", "model": "SimpleBook", "payload": {"title": "X"}, "expected_source_hash": "stale"},
        ]}, expected_error=409)
        assert status == 409
        assert body == {"ok": False, "error": "book cambió en SLDB. Recarga para evitar sobrescribirlo."}
        source_hash = load_document_shard(documents_shard_path(store, "SimpleBook", "book")).source_hash
        status, body = _request_json(f"{base_url}/save", method="POST", payload={"changes": [
            {"id": "book", "action": "update", "model": "SimpleBook", "payload": {"title": "Hashed"}, "expected_source_hash": source_hash},
        ]})
        assert (status, body) == (200, {"ok": True, "saved": ["book"]})
    finally:
        _stop(server, thread)


def test_batch_save_move_track_and_untrack(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    (tmp_path / "loose.md").write_text("# Loose\n", encoding="utf-8")
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/save", method="POST", payload={"changes": [
            {"id": "book", "action": "move", "path": "books/book.md", "expected": {"title": "My Book"}},
            {"id": "loose", "action": "track", "model": "SimpleBook", "path": "loose.md"},
        ]})
        assert (status, body) == (200, {"ok": True, "saved": ["loose", "book"]})
        assert (tmp_path / "books" / "book.md").exists() and not (tmp_path / "book.md").exists()
        status, body = _request_json(f"{base_url}/save", method="POST", payload={"changes": [{"id": "loose", "action": "untrack"}]})
        assert (status, body) == (200, {"ok": True, "saved": ["loose"]})
        assert (tmp_path / "loose.md").exists()
        _, graph = _request_json(f"{base_url}/graph")
        assert [doc["id"] for doc in graph["documents"]] == ["book"]
    finally:
        _stop(server, thread)


def _project_files(root: Path) -> dict[str, str]:
    import hashlib
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob("*")) if p.is_file() and "locks" not in p.parts}


def _track_other(tmp_path: Path) -> None:
    other = tmp_path / "other.md"
    other.write_text("# Other Book\n", encoding="utf-8")
    _doc_track(tmp_path, other)


def _serve(store: Path, pythonpath: str = _PY_ARGS[1]) -> tuple[ThreadingHTTPServer, threading.Thread, str]:
    handler = build_handler(str(store), pythonpath, cors=False)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread, f"http://127.0.0.1:{server.server_address[1]}"


def _stop(server: ThreadingHTTPServer, thread: threading.Thread) -> None:
    server.shutdown()
    server.server_close()
    thread.join(timeout=5)


def _build_store(tmp_path: Path) -> Path:
    _init(tmp_path)
    _model_add(tmp_path)
    doc = tmp_path / "book.md"
    doc.write_text("# My Book\n", encoding="utf-8")
    _doc_track(tmp_path, doc)
    return tmp_path / ".sldb"


def _request_json(
    url: str,
    *,
    method: str = "GET",
    payload: dict | None = None,
    expected_error: int | None = None,
) -> tuple[int, dict]:
    request = Request(url, method=method)
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        for name, value in JSON_HEADERS.items():
            request.add_header(name, value)
    try:
        with urlopen(request, data=data, timeout=5) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if expected_error != exc.code:
            raise
        return exc.code, json.loads(exc.read().decode("utf-8"))


# ── /models* (model lifecycle) y /lint: añadidos por la autoridad HTTP ──────

def _build_gadget_store(tmp_path: Path) -> tuple[Path, str]:
    """Store con un modelo propio en tmp_path: los drafts viven junto al módulo, así no tocan los de otros tests."""
    from sldb.cli import main as cli_main

    module = tmp_path / "kb_gadget.py"
    module.write_text(
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n"
        "class Gadget(StructuredNLDoc):\n"
        '    __template__ = "# \u2e22rev\u2022title\u2e25"\n'
        '    title: str = Field(description="Title.")\n',
        encoding="utf-8",
    )
    _init(tmp_path)
    cli_main(["models", "add", "kb_gadget:Gadget", "--store", str(tmp_path / ".sldb"), "--pythonpath", str(tmp_path)])
    doc = tmp_path / "gadget-1.md"
    doc.write_text("# Widget\n", encoding="utf-8")
    cli_main(["docs", "track", str(doc), "--model", "Gadget", "--store", str(tmp_path / ".sldb"), "--pythonpath", str(tmp_path)])
    return tmp_path / ".sldb", str(tmp_path)


def test_schema_includes_model_graph_dunders(tmp_path: Path) -> None:
    """GET /schema expone containment/references/semantics/template y defaults declarados.

    Los modelos que no declaran un dunder heredan el default de StructuredNLDoc;
    los campos con default_factory omiten la clave ``default``; un default
    explícito ``None`` sí aparece.
    """
    import sys

    store, module_pythonpath = _build_graphdoc_store(tmp_path)
    server, thread, base_url = _serve_with_pythonpath(store, module_pythonpath)
    sys.modules.pop("kb_graphdoc", None)
    try:
        status, schema = _request_json(f"{base_url}/schema")
        assert status == 200
        rich = next(model for model in schema["models"] if model["id"] == "RichBook")
        assert rich["containment"] == {"chapters": ["ChapterDoc"], "notes": ["NoteDoc"]}
        assert rich["references"] == ["owner_id", "related"]
        assert rich["semantics"] == {"type": ["book"], "workspace": ["library"]}
        assert rich["template"] == "# ⸢rev•title⸥"
        fields = {field["name"]: field for field in rich["fields"]}
        assert "default" not in fields["title"]
        assert fields["level"]["default"] == "low"
        assert "default" not in fields["tags"]
        assert fields["owner_id"]["default"] is None

        bare = next(model for model in schema["models"] if model["id"] == "PlainBook")
        assert bare["containment"] == {}
        assert bare["references"] == []
        assert bare["semantics"] == {"representation": ["markdown"], "source": ["document", "markdown"]}
        assert bare["template"] == ""
    finally:
        _stop(server, thread)
        sys.modules.pop("kb_graphdoc", None)


def _build_graphdoc_store(tmp_path: Path) -> tuple[Path, str]:
    """Store con un modelo rico en dunders de grafo y un modelo pelado."""
    from sldb.cli import main as cli_main

    module = tmp_path / "kb_graphdoc.py"
    module.write_text(
        "from enum import StrEnum\n"
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n"
        "class Level(StrEnum):\n"
        '    LOW = "low"\n'
        '    HIGH = "high"\n\n'
        "class RichBook(StructuredNLDoc):\n"
        '    __containment__ = {"chapters": ["ChapterDoc"], "notes": ["NoteDoc"]}\n'
        '    __references__ = ["owner_id", "related"]\n'
        '    __semantics__ = {"type": ["book"], "workspace": ["library"]}\n'
        '    __template__ = "# \u2e22rev\u2022title\u2e25"\n'
        '    title: str = Field(description="Title.")\n'
        '    level: Level = Field(default=Level.LOW, description="Level.")\n'
        '    tags: list[str] = Field(default_factory=list, description="Tags.")\n'
        '    owner_id: str | None = Field(default=None, description="Owner.")\n',
        encoding="utf-8",
    )
    plain = tmp_path / "kb_plaindoc.py"
    plain.write_text(
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n"
        "class PlainBook(StructuredNLDoc):\n"
        '    title: str = Field(description="Title.")\n',
        encoding="utf-8",
    )
    _init(tmp_path)
    cli_main(["models", "add", "kb_graphdoc:RichBook", "--store", str(tmp_path / ".sldb"), "--pythonpath", str(tmp_path)])
    cli_main(["models", "add", "kb_plaindoc:PlainBook", "--store", str(tmp_path / ".sldb"), "--pythonpath", str(tmp_path)])
    return tmp_path / ".sldb", str(tmp_path)


def _serve_with_pythonpath(store: Path, pythonpath: str) -> tuple[ThreadingHTTPServer, threading.Thread, str]:
    handler = build_handler(str(store), pythonpath, cors=False)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread, f"http://127.0.0.1:{server.server_address[1]}"


def test_models_endpoints_use_native_api(tmp_path: Path) -> None:
    import sys

    store, module_pythonpath = _build_gadget_store(tmp_path)
    sys.modules.pop("kb_gadget", None)
    server, thread, base_url = _serve_with_pythonpath(store, module_pythonpath)
    try:
        status, catalog = _request_json(f"{base_url}/models")
        assert status == 200
        gadget = next(model for model in catalog["models"] if model["name"] == "Gadget")
        assert gadget["model_ref"] == "kb_gadget:Gadget"
        assert (gadget["version"], gadget["documents"]) == (1, 1)

        status, detail = _request_json(f"{base_url}/models/detail?model=Gadget")
        assert status == 200 and detail["ok"] is True
        assert {field["name"] for field in detail["model"]["fields"]} == {"title"}
        assert detail["model"]["version"] == 1

        # modelo inexistente: error de dominio en HTTP 200, no un 500
        status, missing = _request_json(f"{base_url}/models/detail?model=Nope")
        assert status == 200 and missing["ok"] is False and "Nope" in missing["error"]

        # parámetro faltante: 400
        status, bad = _request_json(f"{base_url}/models/detail", expected_error=400)
        assert status == 400 and bad["ok"] is False

        status, added = _request_json(
            f"{base_url}/models/fields-add",
            method="POST",
            payload={"model": "Gadget", "field_name": "price", "field_type": "int", "description": "Precio.", "default": "5"},
        )
        assert status == 200 and added["ok"] is True
        assert added["draft_path"].endswith("kb_gadget.py.temp")
        # el draft es un .py.temp junto al módulo; el modelo activo no cambió
        assert (tmp_path / "kb_gadget.py.temp").exists()
        assert "price" not in (tmp_path / "kb_gadget.py").read_text(encoding="utf-8")

        status, validated = _request_json(f"{base_url}/models/validate", method="POST", payload={"model": "Gadget"})
        assert status == 200 and validated["ok"] is True
        assert (validated["valid"], validated["draft"], validated["promoted"]) == (True, True, False)

        status, promoted = _request_json(f"{base_url}/models/promote", method="POST", payload={"model": "Gadget"})
        assert status == 200 and promoted["ok"] is True
        assert (promoted["promoted"], promoted["version"]) == (True, 2)
        assert not (tmp_path / "kb_gadget.py.temp").exists()
        assert "price" in (tmp_path / "kb_gadget.py").read_text(encoding="utf-8")

        # promover sin draft: error de dominio, no 500
        status, again = _request_json(f"{base_url}/models/promote", method="POST", payload={"model": "Gadget"})
        assert status == 200 and again["ok"] is False
        assert "draft" in again["error"]

        status, no_field = _request_json(
            f"{base_url}/models/fields-remove", method="POST", payload={"model": "Gadget"}, expected_error=400
        )
        assert status == 400 and no_field["ok"] is False

        status, edited = _request_json(
            f"{base_url}/models/template-edit",
            method="POST",
            payload={"model": "Gadget", "content": "# \u2e22rev\u2022title\u2e25\n"},
        )
        assert status == 200 and edited["ok"] is True
    finally:
        _stop(server, thread)
        sys.modules.pop("kb_gadget", None)


def test_lint_endpoints_use_real_api(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, lint = _request_json(f"{base_url}/lint")
        assert status == 200
        assert lint["count"] == len(lint["problems"])
        for problem in lint["problems"]:
            assert set(problem) == {"kind", "severity", "doc", "detail"}
        # store fresco sin `edges init`: shards con relación no registrada
        assert any(p["kind"] == "edge" and p["severity"] == "error" for p in lint["problems"])

        # mutar el doc y añadir un enlace roto: aparecen problemas store y link
        (tmp_path / "book.md").write_text("# My Book\n\nSee [[nope]]\n", encoding="utf-8")
        status, lint = _request_json(f"{base_url}/lint")
        assert status == 200
        store_problems = [p for p in lint["problems"] if p["kind"] == "store" and p["doc"] == "book"]
        assert any(p["severity"] == "warning" for p in store_problems)
        link_problems = [p for p in lint["problems"] if p["kind"] == "link" and p["doc"] == "book"]
        assert any("nope" in p["detail"] for p in link_problems)
    finally:
        _stop(server, thread)



def test_document_endpoint_returns_full_ir(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/document?id=book")
        assert status == 200
        assert body["id"] == "book"
        assert body["model_name"] == "SimpleBook"
        assert body["path"] == "book.md"
        assert body["payload"] == {"title": "My Book"}
        assert body["semantic_tags"] == ["representation.markdown", "source.document.markdown"]
        ir = body["ir"]
        assert sorted(ir) == ["context", "context_index", "graph", "nodes", "structure", "surface"]
        assert ir["context"]["semantic"] == {"model": "SimpleBook", "tags": body["semantic_tags"]}
        assert ir["structure"][0]["title"] == "My Book"
        assert "span" in ir["structure"][0]
        assert ir["surface"][0]["kind"] == "heading"
        assert ir["graph"]["nodes"][0]["kind"] == "document"
    finally:
        _stop(server, thread)


def test_document_ir_endpoint_returns_only_ir(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, doc = _request_json(f"{base_url}/document?id=book")
        assert status == 200
        status, ir = _request_json(f"{base_url}/document/ir?id=book")
        assert status == 200
        assert ir == doc["ir"]
        assert "id" not in ir and "payload" not in ir
    finally:
        _stop(server, thread)


def test_document_unknown_doc_returns_404(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/document?id=nope", expected_error=404)
        assert status == 404
        assert body == {"ok": False, "error": "Unknown doc: nope"}

        status, body = _request_json(f"{base_url}/document/ir?id=nope", expected_error=404)
        assert status == 404
    finally:
        _stop(server, thread)


def test_document_missing_id_returns_400(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/document", expected_error=400)
        assert status == 400
        assert body == {"ok": False, "error": "Missing parameter: id"}
    finally:
        _stop(server, thread)


def test_document_unbuildable_ir_returns_422(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, _ = _request_json(f"{base_url}/document?id=book")
        assert status == 200
        # romper el roundtrip: el markdown ya no extrae al modelo -> IR no construible
        (tmp_path / "book.md").write_text("no longer a book\n", encoding="utf-8")
        status, body = _request_json(f"{base_url}/document?id=book", expected_error=422)
        assert status == 422
        assert body["ok"] is False
        assert "title" in body["error"]
    finally:
        _stop(server, thread)


# ── /docs* (document lifecycle) ────────────────────────────────────────────────

def test_docs_create_tracks_and_returns_version(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/docs/create", method="POST", payload={"model": "SimpleBook", "name": "newbook", "payload": {"title": "New Book"}})
        assert status == 200
        assert body["ok"] is True
        assert body["doc"]["id"] == "newbook"
        assert body["doc"]["model_name"] == "SimpleBook"
        assert body["doc"]["path"] == "newbook.md"
        assert body["doc"]["version"] == _hash_d({"title": "New Book"})
        assert strip_block((tmp_path / "newbook.md").read_text(encoding="utf-8")) == "# New Book\n"
        _, graph = _request_json(f"{base_url}/graph")
        assert {doc["id"] for doc in graph["documents"]} == {"book", "newbook"}
    finally:
        _stop(server, thread)


def test_docs_create_duplicate_conflict(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/docs/create", method="POST", payload={"model": "SimpleBook", "name": "book", "payload": {"title": "Nope"}}, expected_error=409)
        assert status == 409
        assert body == {"ok": False, "error": "Ya existe el documento book."}
    finally:
        _stop(server, thread)


def test_docs_create_invalid_payload_422(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/docs/create", method="POST", payload={"model": "SimpleBook", "name": "bad", "payload": {"title": 123}}, expected_error=422)
        assert status == 422
        assert body["ok"] is False
        assert "validation error" in body["error"]
        assert not (tmp_path / "bad.md").exists()
    finally:
        _stop(server, thread)


def test_docs_create_target_file_conflict(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        (tmp_path / "taken.md").write_text("# Taken\n", encoding="utf-8")
        status, body = _request_json(f"{base_url}/docs/create", method="POST", payload={"model": "SimpleBook", "name": "taken", "payload": {"title": "Nope"}}, expected_error=409)
        assert status == 409
        assert body == {"ok": False, "error": "El archivo de taken ya existe; elige otro ID."}
    finally:
        _stop(server, thread)


def test_docs_create_unregistered_model_404(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/docs/create", method="POST", payload={"model": "Nope", "name": "other", "payload": {"title": "X"}}, expected_error=404)
        assert status == 404
        assert body["ok"] is False
        assert "Nope" in body["error"]
    finally:
        _stop(server, thread)


def test_docs_track_existing_file(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        (tmp_path / "loose.md").write_text("# Loose Book\n", encoding="utf-8")
        status, body = _request_json(f"{base_url}/docs/track", method="POST", payload={"model": "SimpleBook", "path": "loose.md"})
        assert status == 200
        assert body["ok"] is True
        assert body["doc"]["id"] == "loose"
        assert body["doc"]["version"] == _hash_d({"title": "Loose Book"})
        _, graph = _request_json(f"{base_url}/graph")
        assert {doc["id"] for doc in graph["documents"]} == {"book", "loose"}
    finally:
        _stop(server, thread)


def test_docs_track_missing_path_404(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/docs/track", method="POST", payload={"model": "SimpleBook", "path": "nope.md"}, expected_error=404)
        assert status == 404
        assert body["ok"] is False
        assert "nope.md" in body["error"]
    finally:
        _stop(server, thread)


def test_docs_untrack_keeps_file_on_disk(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/docs/untrack", method="POST", payload={"name": "book"})
        assert status == 200
        assert body["ok"] is True
        assert body["doc"]["id"] == "book"
        assert body["doc"]["path"] == "book.md"
        assert body["doc"]["version"] == _hash_d({"title": "My Book"})
        assert strip_block((tmp_path / "book.md").read_text(encoding="utf-8")) == "# My Book\n"
        _, graph = _request_json(f"{base_url}/graph")
        assert "book" not in {doc["id"] for doc in graph["documents"]}
    finally:
        _stop(server, thread)


def test_docs_untrack_missing_doc_404(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/docs/untrack", method="POST", payload={"name": "ghost"}, expected_error=404)
        assert status == 404
        assert body == {"ok": False, "error": "Doc 'ghost' not found."}
    finally:
        _stop(server, thread)


def _build_relpkg_store(tmp_path: Path) -> tuple[Path, str]:
    """Store con un modelo en un paquete donde un módulo importa de su hermano por import RELATIVO.

    Es el patrón de AgentsKBs (kb_models/knowledge/rule.py -> from .index_proxies import ...):
    si un endpoint resolviera el modelo por ruta de archivo (nombre de módulo derivado del
    paquete padre), el import relativo rompe con 'No module named <parent>.sibling'.
    """
    from sldb.cli import main as cli_main

    pkg = tmp_path / "kb_models_rel"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "sibling.py").write_text(
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n"
        "class RelBase(StructuredNLDoc):\n"
        '    __template__ = "# \u2e22rev\u2022title\u2e25"\n'
        '    title: str = Field(description="Title.")\n',
        encoding="utf-8",
    )
    (pkg / "relbook.py").write_text(
        "from pydantic import Field\n"
        "from .sibling import RelBase\n\n"
        "class RelBook(RelBase):\n"
        '    author: str = Field(default="", description="Author.")\n',
        encoding="utf-8",
    )
    _init(tmp_path)
    cli_main(["models", "add", "kb_models_rel.relbook:RelBook", "--store", str(tmp_path / ".sldb"), "--pythonpath", str(tmp_path)])
    doc = tmp_path / "rel-book.md"
    doc.write_text("# The Rel Book\n", encoding="utf-8")
    cli_main(["docs", "track", str(doc), "--model", "RelBook", "--store", str(tmp_path / ".sldb"), "--pythonpath", str(tmp_path)])
    return tmp_path / ".sldb", str(tmp_path)


def test_models_endpoints_resolve_relative_imports_by_package_name(tmp_path: Path) -> None:
    """Los cuatro endpoints resuelven el modelo EXACTAMENTE igual: por nombre de paquete.

    Regresión del bug 'No module named kb_models.index_proxies': un loader por ruta de
    archivo rompe `from .sibling import ...`; todos estos endpoints deben dar 200.
    """
    import sys

    store, module_pythonpath = _build_relpkg_store(tmp_path)
    for name in ("kb_models_rel", "kb_models_rel.sibling", "kb_models_rel.relbook"):
        sys.modules.pop(name, None)
    server, thread, base_url = _serve_with_pythonpath(store, module_pythonpath)
    try:
        status, catalog = _request_json(f"{base_url}/models")
        assert status == 200
        assert next(m for m in catalog["models"] if m["name"] == "RelBook")["model_ref"] == "kb_models_rel.relbook:RelBook"

        status, detail = _request_json(f"{base_url}/models/detail?model=RelBook")
        assert status == 200 and detail["ok"] is True
        assert {f["name"] for f in detail["model"]["fields"]} == {"title", "author"}

        status, schema = _request_json(f"{base_url}/schema")
        assert status == 200
        assert next(m for m in schema["models"] if m["id"] == "RelBook")["template"] == "# ⸢rev•title⸥"

        status, graph = _request_json(f"{base_url}/graph")
        assert status == 200
        assert graph["documents"][0] == {
            "id": "rel-book",
            "model_name": "RelBook",
            "path": "rel-book.md",
            "version": _hash_d({"title": "The Rel Book", "author": ""}),
            "payload": {"title": "The Rel Book", "author": ""},
            "semantic_tags": ["representation.markdown", "source.document.markdown"],
            "provenance": {"by": "agent", "at": 0, "via": None, "authority": "generated", "from": [], "declared": False},
        }
    finally:
        _stop(server, thread)
        for name in ("kb_models_rel", "kb_models_rel.sibling", "kb_models_rel.relbook"):
            sys.modules.pop(name, None)


# ── Surfaces de lectura (V1 Store Explorer / V4 / V5 / V7 / V9) ─────────────

def _build_chapter_store(tmp_path: Path) -> Path:
    """Store con un segundo doc con secciones para los endpoints de lectura.

    `guide` trae `## Setup`, que `SimpleBook` no declara: se trackea bajo el modelo
    hijo `BookWithSetup`, que la declara `optrev`. Bajo `SimpleBook` seria ruido
    estructural y `docs track` lo rechaza.
    """
    store = _build_store(tmp_path)
    from sldb.cli import main as cli_main

    cli_main(["models", "add", _SETUP_REF] + _STORE_ARGS(tmp_path) + _PY_ARGS)
    doc = tmp_path / "guide.md"
    doc.write_text("# My Book\n\n## Setup\n\nSet it up.\n", encoding="utf-8")
    cli_main(["docs", "track", str(doc), "--model", "BookWithSetup", "--name", "guide"] + _STORE_ARGS(tmp_path) + _PY_ARGS)
    return store


def test_stores_describe_current_store(tmp_path: Path) -> None:
    store = _build_chapter_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/stores")
        assert status == 200
        assert body == {
            "store": str(store),
            "root": str(tmp_path),
            "model_count": 2,
            "doc_count": 2,
            "hash_a": load_store_index(store).hash_a,
            "stores": [],
        }
    finally:
        _stop(server, thread)


def test_stores_check_reports_mismatched_hash_c(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("SLDB_TRUST_CHAIN", "1")  # no stale sweep on open: the check, not a read, meets the hand edit (2026-12-07)
    store = _build_chapter_store(tmp_path)
    guide = tmp_path / "guide.md"
    guide.write_text("# My Book\n\n## Setup\n\nMutated.\n", encoding="utf-8")
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/stores/check")
        assert status == 200
        assert body["ok"] is True and body["ok"] == body["valid"], "a changed document is an alert; ok and valid agree"
        assert "store/data-mutation" in [a["code"] for a in body["alerts"]]
        assert body["checked"] == 2
        entry = next(item for item in body["mismatched"] if item["doc"] == "guide")
        assert entry["kind"] == "hash_c"
        assert entry["expected"] != entry["actual"]
        assert len(entry["actual"]) == 64
    finally:
        _stop(server, thread)


def test_fields_list_and_single_path(tmp_path: Path) -> None:
    store = _build_chapter_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/fields?doc=book")
        assert status == 200
        assert body["doc"] == "book" and body["model"] == "SimpleBook"
        title = next(f for f in body["fields"] if f["name"] == "title")
        assert title["value"] == "My Book"
        assert title["is_required"] and title["is_list"] is False

        status, body = _request_json(f"{base_url}/fields?doc=book&path=title")
        assert status == 200
        assert body == {"doc": "book", "model": "SimpleBook", "path": "title", "value": "My Book", "type": "str", "is_list": False, "is_required": True, "is_reference": False}

        status, body = _request_json(f"{base_url}/fields?doc=book&path=missing", expected_error=404)
        assert status == 404 and body["ok"] is False
    finally:
        _stop(server, thread)


def test_sections_from_ir_context_index(tmp_path: Path) -> None:
    store = _build_chapter_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/sections?doc=guide")
        assert status == 200
        assert body["doc"] == "guide"
        setup = next(s for s in body["sections"] if s["title"] == "Setup")
        assert setup["path"] == "my-book/setup"
        assert isinstance(setup["field_paths"], list)
    finally:
        _stop(server, thread)


def test_ast_exposes_full_ir_and_sections(tmp_path: Path) -> None:
    store = _build_chapter_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/ast?doc=guide")
        assert status == 200
        doc = body["document"]
        assert doc["name"] == "guide" and doc["model"] == "BookWithSetup"
        # `setup` esta en el payload porque el modelo declara la seccion: declararla es
        # lo que rescata el texto que antes se perdia dentro del documento.
        assert doc["payload"] == {"title": "My Book", "setup": "Set it up."}
        assert any(section["title"] == "Setup" for section in doc["sections"])
        assert "structure" in doc["ir"] and "surface" in doc["ir"]
    finally:
        _stop(server, thread)


def test_extract_and_render(tmp_path: Path) -> None:
    store = _build_chapter_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/extract?doc=book")
        assert status == 200 and body == {"doc": "book", "payload": {"title": "My Book"}}

        status, body = _request_json(f"{base_url}/render?doc=book")
        assert status == 200 and body["markdown"] == "# My Book"

        status, body = _request_json(f"{base_url}/render?model=SimpleBook")
        assert status == 200 and body["template"] == "# ⸢rev•title⸥"
    finally:
        _stop(server, thread)


def test_reader_routes_validate_params(tmp_path: Path) -> None:
    store = _build_chapter_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/fields", expected_error=400)
        assert status == 400 and "doc" in body["error"]

        status, body = _request_json(f"{base_url}/sections?doc=ghost", expected_error=404)
        assert status == 404 and body["ok"] is False

        status, body = _request_json(f"{base_url}/ast?doc=ghost", expected_error=404)
        assert status == 404 and body["ok"] is False

        status, body = _request_json(f"{base_url}/render?doc=ghost", expected_error=404)
        assert status == 404 and body["ok"] is False

        status, body = _request_json(f"{base_url}/render?doc=book&format=html")
        assert status == 200 and body["markdown"] == "# My Book"
    finally:
        _stop(server, thread)


# ── GET /find: la búsqueda del CLI expuesta sobre HTTP ──────────────────────

def test_find_physical_search(tmp_path: Path) -> None:
    store = _build_chapter_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/find?q=book&in=physical&type=doc")
        assert status == 200
        names = [result["name"] for result in body["results"]]
        assert "book" in names
        assert all(result["kind"] == "doc" for result in body["results"])
    finally:
        _stop(server, thread)


def test_find_semantic_search(tmp_path: Path) -> None:
    store = _build_chapter_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/find?q=markdown&in=semantic&type=doc")
        assert status == 200
        names = [result["name"] for result in body["results"]]
        assert "book" in names and "guide" in names
    finally:
        _stop(server, thread)


def test_find_where_predicate_filters_and_invalid_where_is_400(tmp_path: Path) -> None:
    store = _build_chapter_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        url = f"{base_url}/find?q=book&in=physical&type=doc&where={quote('has(title)')}"
        status, body = _request_json(url)
        assert status == 200
        assert body["results"] and body["results"][0]["name"] == "book"

        status, body = _request_json(f"{base_url}/find?q=book&in=physical&where=nonsense(missing", expected_error=400)
        assert status == 400
        assert "no evaluator understands" in body["error"]
    finally:
        _stop(server, thread)


def test_find_limit_and_select(tmp_path: Path) -> None:
    store = _build_chapter_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/find?q=markdown&in=semantic&limit=2")
        assert status == 200
        assert len(body["results"]) == 2

        status, body = _request_json(f"{base_url}/find?q=book&in=physical&type=doc&select=kind,name,doc")
        assert status == 200
        assert set(body["results"][0].keys()) == {"kind", "name", "doc"}
    finally:
        _stop(server, thread)


def test_find_flags_and_param_validation(tmp_path: Path) -> None:
    store = _build_chapter_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/find?q=bok&in=physical&type=doc&fuzzy=1")
        assert status == 200
        names = [result["name"] for result in body["results"]]
        assert "book" in names

        status, body = _request_json(f"{base_url}/find?q=book&in=bogus", expected_error=400)
        assert status == 400 and "Invalid parameter in" in body["error"]

        status, body = _request_json(f"{base_url}/find?q=book&type=bogus", expected_error=400)
        assert status == 400 and "Invalid parameter type" in body["error"]

        status, body = _request_json(f"{base_url}/find?q=book&limit=abc", expected_error=400)
        assert status == 400 and "Invalid parameter limit" in body["error"]

        status, body = _request_json(f"{base_url}/find", expected_error=400)
        assert status == 400 and "Missing parameter: q" in body["error"]
    finally:
        _stop(server, thread)


_BROKEN_MODEL = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class BrokenDoc(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")
'''


def test_schema_declares_models_that_cannot_load(tmp_path: Path) -> None:
    """Un modelo que no importa sale en `unavailable`; los demas se describen igual.

    Antes, un solo modelo roto tumbaba la respuesta entera: un store con veinte
    modelos y uno roto devolvia cero. Degradacion en silencio, invertida.
    """
    import sys

    from sldb.cli import main as cli_main

    store = _build_store(tmp_path)
    module = tmp_path / "broken_models.py"
    module.write_text(_BROKEN_MODEL, encoding="utf-8")
    cli_main(["models", "add", "broken_models:BrokenDoc", "--store", str(store), "--pythonpath", str(tmp_path)])
    module.unlink()
    sys.modules.pop("broken_models", None)

    server, thread, base_url = _serve(store)
    try:
        status, schema = _request_json(f"{base_url}/schema")
        assert status == 200
        assert [model["id"] for model in schema["models"]] == ["SimpleBook"]
        broken = schema["unavailable"][0]
        assert broken["model"] == "BrokenDoc"
        assert broken["model_ref"] == "broken_models:BrokenDoc"
        assert broken["error"]
    finally:
        _stop(server, thread)


def test_schema_reports_no_unavailable_models_for_a_healthy_store(tmp_path: Path) -> None:
    """La clave va siempre, y vacia cuando todo carga: contrato estable para la UI."""
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, schema = _request_json(f"{base_url}/schema")
        assert status == 200
        assert schema["unavailable"] == []
    finally:
        _stop(server, thread)


def test_batch_save_delete_removes_the_file_it_created(tmp_path: Path) -> None:
    """Create then delete through /save leaves no residue on disk.

    Regression: the batch delete used to untrack the document, so the graph lost it
    while the `.md` stayed. The store said the document did not exist and the file
    was still there, so re-tracking the directory resurrected it.
    """
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, _ = _request_json(f"{base_url}/save", method="POST", payload={"changes": [
            {"id": "zz", "action": "create", "model": "SimpleBook", "payload": {"title": "Z"}},
        ]})
        assert status == 200
        created = tmp_path / "zz.md"
        assert created.exists()

        status, body = _request_json(f"{base_url}/save", method="POST", payload={"changes": [
            {"id": "zz", "action": "delete", "expected": {"title": "Z"}},
        ]})
        assert status == 200 and body == {"ok": True, "saved": ["zz"]}
        assert not created.exists(), "delete reported ok but left the file on disk"
        _, graph = _request_json(f"{base_url}/graph")
        assert "zz" not in {doc["id"] for doc in graph["documents"]}
    finally:
        _stop(server, thread)


# ── GET /document/segments: el documento como literales + spans editables ────

def test_document_segments_returns_literals_and_field_spans(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/document/segments?id=book")
        assert status == 200
        assert body["doc"] == "book" and body["model"] == "SimpleBook"
        assert body["path"] == "book.md" and body["canonical"] is True
        assert body["text"] == "# My Book"
        assert body["payload"] == {"title": "My Book"}
        # los segmentos recomponen el texto canónico exactamente
        assert "".join(segment["text"] for segment in body["segments"]) == body["text"]
        assert [segment["type"] for segment in body["segments"]] == ["literal", "field"]
        field = body["segments"][1]
        assert field["path"] == "title" and field["marker"] == "rev"
        assert field["editable"] is True and field["kind"] == "string"
        assert field["value"] == "My Book"
        assert body["text"][field["start"]:field["end"]] == "My Book"
    finally:
        _stop(server, thread)


def test_document_segments_unknown_doc_returns_404(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/document/segments?id=nope", expected_error=404)
        assert status == 404
        assert body == {"ok": False, "error": "Unknown doc: nope"}
    finally:
        _stop(server, thread)


def test_document_segments_missing_id_returns_400(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/document/segments", expected_error=400)
        assert status == 400
        assert body == {"ok": False, "error": "Missing parameter: id"}
    finally:
        _stop(server, thread)


def test_document_segments_unrenderable_doc_returns_422(tmp_path: Path) -> None:
    """Un doc trackeado cuyo payload ya no instancia su modelo es 422, no un 500.

    Hay que invalidar la caché runtime además de romper el archivo: el payload
    indexado sigue siendo válido hasta que alguien lo relee, que es exactamente
    lo que pasa al reiniciar el servidor.
    """
    from sldb.store.runtime_cache import invalidate_runtime_cache

    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, _ = _request_json(f"{base_url}/document/segments?id=book")
        assert status == 200
        # el markdown ya no extrae el campo requerido: el payload no instancia el modelo
        (tmp_path / "book.md").write_text("no longer a book\n", encoding="utf-8")
        invalidate_runtime_cache()
        status, body = _request_json(f"{base_url}/document/segments?id=book", expected_error=422)
        assert status == 422
        assert body["ok"] is False
        assert "title" in body["error"]
    finally:
        invalidate_runtime_cache()
        _stop(server, thread)


# ── POST /extract/segments: campos de un modelo sobre markdown crudo ────────

def test_extract_segments_locates_fields_in_raw_markdown(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(
            f"{base_url}/extract/segments", method="POST",
            payload={"model": "SimpleBook", "markdown": "# Some Title"},
        )
        assert status == 200
        assert body["model"] == "SimpleBook"
        assert body["text"] == "# Some Title"
        assert body["payload"] == {"title": "Some Title"}
        assert body["canonical_text"] == "# Some Title"
        assert [f["path"] for f in body["fields"]] == ["title"]
        title = body["fields"][0]
        assert title["alignment"] == "exact" and title["editable"] is True
        # los offsets direccionan el markdown crudo, no el render canónico
        assert body["text"][title["start"]:title["end"]] == title["text"] == "Some Title"
        assert body["unmatched"] == []
        assert 0.0 <= body["coverage"] <= 1.0
    finally:
        _stop(server, thread)


def test_extract_segments_reports_text_the_template_does_not_explain(tmp_path: Path) -> None:
    """Lo que sobra del markdown crudo se declara en ``unmatched``, recortado."""
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(
            f"{base_url}/extract/segments", method="POST",
            payload={"model": "SimpleBook", "markdown": "# T\n\nparrafo suelto"},
        )
        assert status == 200
        assert [run["text"] for run in body["unmatched"]] == ["parrafo suelto"]
        for run in body["unmatched"]:
            assert body["text"][run["start"]:run["end"]] == run["text"]
    finally:
        _stop(server, thread)


def test_extract_segments_rejects_a_malformed_body_with_400(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        for payload in ({}, {"model": "SimpleBook"}, {"markdown": "# T"},
                        {"model": 7, "markdown": "# T"}, {"model": "", "markdown": "# T"},
                        {"model": "SimpleBook", "markdown": None}):
            status, body = _request_json(
                f"{base_url}/extract/segments", method="POST", payload=payload, expected_error=400
            )
            assert status == 400, payload
            assert body == {"ok": False, "error": "Expected {model: str, markdown: str}."}
    finally:
        _stop(server, thread)


def test_extract_segments_distinguishes_unknown_model_from_bad_markdown(tmp_path: Path) -> None:
    """Un modelo que no existe (404) y un markdown que no extrae (422) son cosas distintas.

    El parche externo metía ambas en un mismo ``except Exception``. Un cliente
    tiene que poder diferenciar un typo en el nombre del modelo de un documento
    que hay que arreglar.
    """
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(
            f"{base_url}/extract/segments", method="POST",
            payload={"model": "NoSuchModel", "markdown": "# T"}, expected_error=404,
        )
        assert status == 404
        assert body["kind"] == "model"
        assert "NoSuchModel" in body["error"]

        status, body = _request_json(
            f"{base_url}/extract/segments", method="POST",
            payload={"model": "SimpleBook", "markdown": "sin heading, no extrae"}, expected_error=422,
        )
        assert status == 422
        assert body["kind"] == "extraction"
        assert body["details"]["model"] == "SimpleBook"
        # error legible, no un stacktrace
        assert "does not extract as 'SimpleBook'" in body["error"]
        assert "Traceback" not in body["error"]
    finally:
        _stop(server, thread)


# ── GET /schema: un modelo roto no puede tumbar la respuesta entera ─────────

def _build_broken_model_store(tmp_path: Path) -> tuple[Path, str]:
    """Store con un modelo sano y otro cuyo módulo no importa."""
    from sldb.cli import main as cli_main

    (tmp_path / "kb_ok.py").write_text(
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n"
        "class OkDoc(StructuredNLDoc):\n"
        '    __template__ = "# \u2e22rev\u2022title\u2e25"\n'
        '    title: str = Field(description="Title.")\n',
        encoding="utf-8",
    )
    (tmp_path / "kb_broken.py").write_text(
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n"
        "class BrokenDoc(StructuredNLDoc):\n"
        '    __template__ = "# \u2e22rev\u2022title\u2e25"\n'
        '    title: str = Field(description="Title.")\n',
        encoding="utf-8",
    )
    _init(tmp_path)
    store = str(tmp_path / ".sldb")
    cli_main(["models", "add", "kb_ok:OkDoc", "--store", store, "--pythonpath", str(tmp_path)])
    cli_main(["models", "add", "kb_broken:BrokenDoc", "--store", store, "--pythonpath", str(tmp_path)])
    # el módulo deja de importar DESPUÉS de registrarse: es el caso real
    (tmp_path / "kb_broken.py").write_text("import a_module_that_does_not_exist\n", encoding="utf-8")
    return tmp_path / ".sldb", str(tmp_path)


def test_schema_degrades_per_model_instead_of_losing_the_response(tmp_path: Path) -> None:
    """Un store con un modelo irresoluble devuelve los que sí cargan, no cero.

    Y declara el que falló: omitirlo en silencio dejaría al consumidor viendo
    un store con menos modelos de los que tiene y sin forma de saberlo.
    """
    import sys

    store, module_pythonpath = _build_broken_model_store(tmp_path)
    server, thread, base_url = _serve_with_pythonpath(store, module_pythonpath)
    for name in ("kb_ok", "kb_broken"):
        sys.modules.pop(name, None)
    try:
        status, schema = _request_json(f"{base_url}/schema")
        assert status == 200
        assert [model["id"] for model in schema["models"]] == ["OkDoc"]
        assert len(schema["unavailable"]) == 1
        broken = schema["unavailable"][0]
        assert broken["model"] == "BrokenDoc"
        assert broken["model_ref"] == "kb_broken:BrokenDoc"
        assert broken["error"]
    finally:
        _stop(server, thread)
        for name in ("kb_ok", "kb_broken"):
            sys.modules.pop(name, None)


def test_graph_declares_models_whose_documents_are_missing(tmp_path: Path) -> None:
    """Un modelo irresoluble saca sus documentos de /graph; el modelo se declara.

    ``sldb.store.query._load_one`` resuelve cada modelo y hace ``continue`` si no
    puede: se lleva TODOS los documentos de ese modelo en silencio. Cambiar esa
    función tocaría 21 call sites, así que la degradación se hace visible acá.
    Sin esto, un store a medio romper se ve como un store chico.
    """
    import sys
    from sldb.cli import main as cli_main

    store, module_pythonpath = _build_broken_model_store(tmp_path)
    doc = tmp_path / "ok-1.md"
    doc.write_text("# Fine\n", encoding="utf-8")
    cli_main(["docs", "track", str(doc), "--model", "OkDoc", "--store", str(store), "--pythonpath", module_pythonpath])
    server, thread, base_url = _serve_with_pythonpath(store, module_pythonpath)
    for name in ("kb_ok", "kb_broken"):
        sys.modules.pop(name, None)
    try:
        status, body = _request_json(f"{base_url}/graph")
        assert status == 200
        assert [d["model_name"] for d in body["documents"]] == ["OkDoc"]
        assert [u["model"] for u in body["unavailable"]] == ["BrokenDoc"]
        assert body["unavailable"][0]["error"]
    finally:
        _stop(server, thread)
        for name in ("kb_ok", "kb_broken"):
            sys.modules.pop(name, None)


def test_graph_reports_no_unavailable_models_for_a_healthy_store(tmp_path: Path) -> None:
    """La clave existe siempre y va vacía cuando todo carga."""
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/graph")
        assert status == 200
        assert body["unavailable"] == []
        assert len(body["documents"]) == 1
    finally:
        _stop(server, thread)


# ── GET /docs/select: `sldb docs select` sobre HTTP, misma respuesta ─────────

def test_docs_select_answers_as_the_cli_does(tmp_path: Path, capsys) -> None:
    from sldb.cli import main as cli_main

    store = _build_chapter_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        capsys.readouterr()  # what building the store printed
        assert cli_main(["docs", "select", "--prefix", "b", "--path-glob", "*.md", "--one", "--format", "json", "--store", str(store)]) == 0
        printed = json.loads(capsys.readouterr().out)
        status, body = _request_json(f"{base_url}/docs/select?prefix=b&path_glob={quote('*.md')}&one=1")
        assert (status, body) == (200, printed)
        assert body["documents"] == [{"export_id": "SimpleBook:book", "model": "SimpleBook", "name": "book", "path": "book.md"}]

        status, body = _request_json(f"{base_url}/docs/select?model=SimpleBook")
        assert status == 200 and [row["export_id"] for row in body["documents"]] == ["SimpleBook:book", "BookWithSetup:guide"]

        status, body = _request_json(f"{base_url}/docs/select?prefix=zzz&one=true", expected_error=404)
        assert (status, body) == (404, {"ok": False, "error": "Unknown document: prefix='zzz'"})

        status, body = _request_json(f"{base_url}/docs/select?model=SimpleBook&one=1", expected_error=409)
        assert status == 409 and body["candidates"] == ["SimpleBook:book", "BookWithSetup:guide"]
        assert body["error"] == "Ambiguous selection model='SimpleBook': SimpleBook:book, BookWithSetup:guide"

        status, body = _request_json(f"{base_url}/docs/select?where=nonsense(missing", expected_error=400)
        assert status == 400 and "no evaluator understands" in body["error"]
    finally:
        _stop(server, thread)


# ── /project-graph/* and /edges?include_linked (GD21) ──────────────────────────

def test_project_graph_endpoints_answer_what_the_cli_prints(declared_project: Path, capsys) -> None:  # noqa: F811
    store = declared_project / ".sldb"
    server, thread, base_url = _serve(store, str(declared_project))
    try:
        for query, argv in (("nodes?kind=card", ["nodes", "--kind", "card"]), ("nodes", ["nodes"]), ("edges?to=source_file:src/app.py", ["edges", "--to", "source_file:src/app.py"]), ("edges?from=card:card-c", ["edges", "--from", "card:card-c"]), ("missing", ["missing"])):
            status, body = _request_json(f"{base_url}/project-graph/{query}")
            assert cli_main(["graph", "project", *argv, "--store", str(store), "--format", "json"]) == 0
            assert (status, body) == (200, json.loads(capsys.readouterr().out)), query
        assert [e["provenance_locator"] for e in _request_json(f"{base_url}/project-graph/edges?to=source_file:src/app.py")[1]["edges"]] == ["line:11:path", "line:8:path"]
        for query in ("edges", "edges?from=a&to=b"):
            status, body = _request_json(f"{base_url}/project-graph/{query}", expected_error=400)
            assert status == 400 and body["ok"] is False and "from" in body["error"]
        status, body = _request_json(f"{base_url}/project-graph/nope", expected_error=404)
        assert status == 404
    finally:
        _stop(server, thread)


def test_project_graph_endpoints_need_a_declared_project_graph(tmp_path: Path) -> None:
    from sldb.stores.declare_store import declare_store
    from sldb.stores.store_declaration import save_declaration

    store = _build_store(tmp_path)
    save_declaration(store, declare_store(store, tmp_path))
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/project-graph/missing", expected_error=400)
        assert status == 400 and body["ok"] is False and "declares no project_graph" in body["error"]
    finally:
        _stop(server, thread)


def test_edges_include_linked_false_leaves_the_linked_stores_out(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    annex_root = tmp_path / "annex"
    annex_root.mkdir()
    api.link_store(store, _build_store(annex_root), "annex")
    server, thread, base_url = _serve(store)
    try:
        status, linked = _request_json(f"{base_url}/edges?from=annex:SimpleBook:book")
        assert status == 200 and {edge["relation"] for edge in linked["edges"]} == {"has_section", "tagged_as"}
        status, local = _request_json(f"{base_url}/edges?from=annex:SimpleBook:book&include_linked=false")
        assert status == 200 and local["edges"] == []
        status, same = _request_json(f"{base_url}/edges?to=SimpleBook:book&include_linked=true")
        assert status == 200 and [edge["relation"] for edge in same["edges"]] == ["has_document"]
        status, bad = _request_json(f"{base_url}/edges?from=SimpleBook:book&include_linked=maybe", expected_error=400)
        assert status == 400 and bad == {"ok": False, "error": "Invalid parameter include_linked: expected true or false"}
    finally:
        _stop(server, thread)


# ── GET /edges/referrers and POST /edges/rewrite (GD22) ────────────────────────

def test_edges_referrers_and_rewrite_answer_what_the_cli_prints(reference_world, capsys) -> None:  # noqa: F811
    from test_referrers import EXPECTED

    world = reference_world
    server, thread, base_url = _serve(world.store, world.py)
    try:
        capsys.readouterr()
        assert cli_main(["edges", "referrers", "card-a", "--store", str(world.store), "--format", "json"]) == 0
        status, body = _request_json(f"{base_url}/edges/referrers?target=card-a")
        assert (status, body) == (200, json.loads(capsys.readouterr().out)) and body == EXPECTED
        before = world.digests()
        assert cli_main(["edges", "rewrite", "card-a", "--to", "card-a2", "--dry-run", "--store", str(world.store), "--pythonpath", world.py, "--format", "json"]) == 0
        status, body = _request_json(f"{base_url}/edges/rewrite", method="POST", payload={"target": "card-a", "replacement": "card-a2", "dry_run": True})
        assert (status, body) == (200, json.loads(capsys.readouterr().out)) and len(body["changed"]) == 5 and world.digests() == before
        status, body = _request_json(f"{base_url}/edges/rewrite", method="POST", payload={"target": "card-a", "replacement": None})
        assert status == 200 and [c["after"] for c in body["changed"]] == [None, None, None] and len(body["skipped"]) == 2
        assert "about" not in world.payload("Card:card-b") and world.payload("Card:card-c")["related"] == ["card-x", "card-z"]
        for query, payload, code in (("referrers", None, 400), ("referrers?target=nope", None, 404), ("rewrite", {"target": "card-a"}, 400), ("rewrite", {"replacement": None}, 400), ("rewrite", {"target": "card-a", "replacement": 3}, 400), ("rewrite", {"target": "card-a", "replacement": None, "dry_run": "yes"}, 400), ("rewrite", {"target": "nope", "replacement": None}, 404)):
            status, body = _request_json(f"{base_url}/edges/{query}", method="GET" if payload is None else "POST", payload=payload, expected_error=code)
            assert status == code and body["ok"] is False and body["error"], query
    finally:
        _stop(server, thread)


# ── GET /views and GET /views/<name> (GD25) ─────────────────────────────────────

def _request_with_etag(url: str, if_none_match: str | None = None) -> tuple[int, dict | None, str | None]:
    """`(status, body, ETag)`; a 304 has no body."""
    request = Request(url, method="GET")
    if if_none_match is not None:
        request.add_header("If-None-Match", if_none_match)
    try:
        with urlopen(request, timeout=5) as response:
            return response.status, json.loads(response.read().decode("utf-8")), response.headers.get("ETag")
    except HTTPError as exc:
        if exc.code != 304:
            raise
        assert exc.read() == b""
        return exc.code, None, exc.headers.get("ETag")


def test_views_routes_answer_what_the_cli_prints_with_an_etag_and_304(view_world, capsys) -> None:  # noqa: F811
    from test_views import RULE

    world = view_world
    server, thread, base_url = _serve(world.store, world.py)
    try:
        capsys.readouterr()
        assert cli_main(["views", "run", "tablero", "--param", "owner=bo", "--store", str(world.store), "--format", "json"]) == 0
        printed = json.loads(capsys.readouterr().out)
        status, body, etag = _request_with_etag(f"{base_url}/views/tablero?owner=bo")
        assert (status, body) == (200, printed) and etag == f'"{body["revision"]}"'
        assert _request_with_etag(f"{base_url}/views/tablero?owner=bo", etag) == (304, None, etag)
        assert _request_with_etag(f"{base_url}/views/tablero?owner=bo", f'W/{etag}, "other"') == (304, None, etag)
        world.save("Item", "i1", {"title": "I1 moved", "status": "open", "owner": "ana", "stage": "Stage:open", "depends_on": []})
        status, body, moved = _request_with_etag(f"{base_url}/views/tablero?owner=bo", etag)
        assert status == 200 and moved != etag and body["revision"] == moved.strip('"')
        world.save("RuleDoc", "owned", {**RULE, "message": "an owner, please"})
        status, body, edited = _request_with_etag(f"{base_url}/views/tablero?owner=bo", moved)
        assert status == 200 and edited not in (etag, moved) and body["revision"] == edited.strip('"')
        assert cli_main(["views", "list", "--store", str(world.store), "--format", "json"]) == 0
        status, listed = _request_json(f"{base_url}/views")
        assert (status, listed) == (200, json.loads(capsys.readouterr().out)) and [v["name"] for v in listed["views"]] == ["tablero"]
    finally:
        _stop(server, thread)


def test_views_routes_refuse_and_leave_the_projection_routes_as_they_were(view_world) -> None:  # noqa: F811
    world = view_world
    world.doc("ViewDoc", "graph", {"id": "graph", "name": "graph", "title": "Graph", "nodes": [{"model": "Item"}]})
    server, thread, base_url = _serve(world.store, world.py)
    try:
        for query, code in (("/views/nope", 404), ("/views/graph", 400), ("/views/tablero?who=x", 400), ("/views/tablero/extra", 404)):
            status, body = _request_json(f"{base_url}{query}", expected_error=code)
            assert status == code and body["ok"] is False and body["error"], query
        status, body = _request_json(f"{base_url}/views/graph", expected_error=400)
        assert "'graph' is a projection view" in body["error"]
        status, projections = _request_json(f"{base_url}/views/projection")
        assert status == 200 and [v["ref"] for v in projections["views"]] == ["ViewDoc:graph", "ViewDoc:tablero"]
        status, evaluated = _request_json(f"{base_url}/views/projection/evaluate?view=ViewDoc:graph")
        assert status == 200 and {"nodes", "edges", "layout"} <= set(evaluated)
        status, body = _request_json(f"{base_url}/views/projection/evaluate", expected_error=400)
        assert status == 400 and body == {"ok": False, "error": "Missing parameter: view (or ref)"}
    finally:
        _stop(server, thread)


# ── docs/user-manual.md §10 lista todas las rutas de sldb serve ──────────────

def _dict_routes() -> set[str]:
    """Las rutas que los módulos de serve registran en dicts o tuplas, importadas."""
    from sldb.cli.serve import changes_routes, docs_routes, document_routes, edges_routes, graph_routes, models_routes, notations_routes, project_graph_routes
    get = {*edges_routes.EDGE_ROUTES, *graph_routes.GRAPH_ROUTES, *project_graph_routes.PROJECT_GRAPH_ROUTES, *document_routes.DOCUMENT_ROUTES, *models_routes._GET_ROUTES}
    post = {*models_routes._POST_ROUTES, *docs_routes._ACTION_ROUTES, *changes_routes.CHANGE_ROUTES}
    keyed = {*notations_routes._NOTATION_ROUTES, *notations_routes._VIEW_ROUTES}
    return {f"GET {r}" for r in get} | {f"POST {r}" for r in post} | {f"{m} {r}" for m, r in keyed}


def _dispatcher_routes() -> set[str]:
    """Las rutas que `routes.py` despacha sin dict importable: los `route == "/x"` (o `!=`)
    y las claves del dict local de `dispatch_get`, leídos con `ast`. Una función que termina en `_post` es POST."""
    import ast
    import inspect

    from sldb.cli.serve import routes

    found = set()
    for fn in ast.parse(inspect.getsource(routes)).body:
        method = "POST" if getattr(fn, "name", "").endswith("_post") else "GET"
        for node in ast.walk(fn):
            if isinstance(node, ast.Compare) and isinstance(node.left, ast.Name) and node.left.id == "route" and isinstance(node.ops[0], (ast.Eq, ast.NotEq)):
                found |= {f"{method} {c.value}" for c in node.comparators if isinstance(c, ast.Constant)}
            if isinstance(node, ast.Dict):
                found |= {f"{method} {k.value}" for k in node.keys if isinstance(k, ast.Constant) and str(k.value).startswith("/")}
    return found


# Las rutas con un tramo variable: `views_routes.dispatch_views` toma el nombre de
# `route.removeprefix("/views/")` y `anchor_routes.dispatch_anchor` el de
# `route.removeprefix("/anchors/")`.
_PATH_PARAM_ROUTES = {"GET /views/<name>", "GET /anchors/<name>"}


def _manual_routes() -> set[str]:
    """La primera columna (`MÉTODO /path`) de la tabla de rutas de §10 del manual."""
    text = (Path(__file__).parents[4] / "docs" / "user-manual.md").read_text(encoding="utf-8")
    section = text.split("### HTTP (`sldb serve`)", 1)[1].split("\n### ", 1)[0]
    cells = [line.split("|")[1].strip() for line in section.splitlines() if line.startswith("| `")]
    return {cell.strip("`") for cell in cells}


def test_user_manual_lists_every_serve_route() -> None:
    code = _dict_routes() | _dispatcher_routes() | _PATH_PARAM_ROUTES
    manual = _manual_routes()
    assert code - manual == set(), f"rutas de sldb serve que el manual no nombra: {sorted(code - manual)}"
    assert manual - code == set(), f"rutas del manual que sldb serve no registra: {sorted(manual - code)}"


def test_documented_path_param_route_is_served(tmp_path: Path) -> None:
    """`GET /views/<name>` no es una ruta desconocida: un nombre que no existe es 404 de vista."""
    store = _build_store(tmp_path)
    server, thread, base = _serve(store)
    try:
        status, body = _request_json(f"{base}/views/no-such-view", expected_error=404)
    finally:
        _stop(server, thread)
    assert status == 404
    assert "Unknown route" not in body["error"]


# ── /events y /events/stream (write-event-stream fase 3) ─────────────────────


def _next_sse_frame(response: Any) -> dict[str, str]:
    frame: dict[str, str] = {}
    while True:
        line = response.readline().decode("utf-8").strip()
        if not line:
            if frame:
                return frame
            continue
        key, _, value = line.partition(": ")
        frame[key] = value


def test_events_poll_exposes_a_write_and_resumes_from_cursor(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base = _serve(store)
    try:
        status, baseline = _request_json(f"{base}/events")
        assert status == 200 and baseline["cursor"]
        _request_json(f"{base}/save", method="POST", payload={"doc": "book", "payload": {"title": "Streamed"}})
        status, body = _request_json(f"{base}/events?desde={quote(baseline['cursor'], safe='')}")
        assert status == 200
        assert [e["subject"] for e in body["events"]] == ["SimpleBook:book"]
        assert body["events"][0]["type"].startswith("sldb.document.")
        status, again = _request_json(f"{base}/events?desde={quote(body['cursor'], safe='')}")
        assert status == 200 and again["events"] == []
        status, bad = _request_json(f"{base}/events?desde=no-es-un-cursor", expected_error=400)
        assert status == 400 and bad["ok"] is False
    finally:
        _stop(server, thread)


def test_events_stream_pushes_a_write_and_last_event_id_does_not_repeat(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    handler = build_handler(str(store), _PY_ARGS[1], cors=False)
    handler.events_poll_interval = 0.05  # type: ignore[attr-defined]
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    cursor = ""
    try:
        _, baseline = _request_json(f"{base}/events")
        request = Request(f"{base}/events/stream?desde={quote(baseline['cursor'], safe='')}")
        with urlopen(request, timeout=10) as stream:
            assert stream.headers.get_content_type() == "text/event-stream"
            _request_json(f"{base}/save", method="POST", payload={"doc": "book", "payload": {"title": "Pushed"}})
            frame: dict[str, str] = {}
            while "data" not in frame:
                frame = _next_sse_frame(stream)  # heartbeats (comment frames) pass by
            event = json.loads(frame["data"])
            assert event["subject"] == "SimpleBook:book" and event["type"].startswith("sldb.document.")
            cursor = frame["id"]  # the SSE id is the cursor to resume from
            assert cursor
        # Reconnecting with that Last-Event-ID must not repeat the event: only heartbeats arrive.
        request = Request(f"{base}/events/stream", headers={"Last-Event-ID": cursor})
        with urlopen(request, timeout=10) as stream:
            for _ in range(5):
                assert "data" not in _next_sse_frame(stream)
    finally:
        _stop(server, thread)
