"""`sldb serve` acepta el selector `Tipo/nombre` (en segments también `Tipo:nombre` y la ruta) en las rutas de documento y en POST /save.

Dos documentos homónimos en modelos distintos (mismo nombre `pagina`) se abren
y se guardan cada uno por las cuatro rutas: GET /document, GET /document/ir,
GET /document/segments y POST /save (simple y por lote).
"""

from __future__ import annotations

import json
import sys
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

import pytest

from sldb.anchors.segments import build_document_segments
from sldb.cli import main as cli_main
from sldb.cli.serve.http_server import build_handler
from sldb.core.exceptions import SLDBDocumentTargetError
from sldb.models.provenance_block import strip_block
from test_cli_store import _PY_ARGS, _STORE_ARGS, _init

_MODULE = "kb_homonimos_t61"
JSON_HEADERS = {"Content-Type": "application/json"}


def _build_store(tmp_path: Path) -> Path:
    module = tmp_path / f"{_MODULE}.py"
    module.write_text(
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n"
        "class AlphaDoc(StructuredNLDoc):\n"
        '    __template__ = "# ⸢rev•title⸥"\n'
        '    title: str = Field(description="Title.")\n\n'
        "class BetaDoc(StructuredNLDoc):\n"
        '    __template__ = "# ⸢rev•title⸥"\n'
        '    title: str = Field(description="Title.")\n',
        encoding="utf-8",
    )
    _init(tmp_path)
    for model in ("AlphaDoc", "BetaDoc"):
        cli_main(["models", "add", f"{_MODULE}:{model}"] + _STORE_ARGS(tmp_path) + ["--pythonpath", str(tmp_path)])
    for folder, model, title in (
        ("alpha", "AlphaDoc", "Pagina Alpha"),
        ("beta", "BetaDoc", "Pagina Beta"),
    ):
        doc = tmp_path / folder / "pagina.md"
        doc.parent.mkdir()
        doc.write_text(f"# {title}\n", encoding="utf-8")
        cli_main(["docs", "track", str(doc), "--model", model] + _STORE_ARGS(tmp_path) + ["--pythonpath", str(tmp_path)])
    return tmp_path / ".sldb"


def _serve(store: Path, tmp_path: Path) -> tuple[ThreadingHTTPServer, threading.Thread, str]:
    handler = build_handler(str(store), str(tmp_path), cors=False)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread, f"http://127.0.0.1:{server.server_address[1]}"


def _stop(server: ThreadingHTTPServer, thread: threading.Thread) -> None:
    server.shutdown()
    server.server_close()
    thread.join(timeout=5)
    sys.modules.pop(_MODULE, None)


def _request_json(url: str, *, method: str = "GET", payload: dict | None = None, expected_error: int | None = None) -> tuple[int, dict]:
    request = Request(url, method=method)
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        for key, value in JSON_HEADERS.items():
            request.add_header(key, value)
    try:
        with urlopen(request, data=data, timeout=5) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if expected_error != exc.code:
            raise
        return exc.code, json.loads(exc.read().decode("utf-8"))


def test_documento_ir_y_segments_aceptan_tipo_nombre_con_homonimos(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base = _serve(store, tmp_path)
    try:
        for selector, model, title, folder in (
            ("AlphaDoc/pagina", "AlphaDoc", "Pagina Alpha", "alpha"),
            ("BetaDoc/pagina", "BetaDoc", "Pagina Beta", "beta"),
        ):
            quoted = quote(selector, safe="")
            status, doc = _request_json(f"{base}/document?id={quoted}")
            assert status == 200, doc
            assert doc["model_name"] == model
            assert doc["id"] == "pagina"
            assert doc["path"] == f"{folder}/pagina.md"
            assert doc["payload"] == {"title": title}

            status, ir = _request_json(f"{base}/document/ir?id={quoted}")
            assert status == 200, ir
            assert ir["context"]["semantic"]["model"] == model
            assert ir["context"]["physical"]["path"] == f"{folder}/pagina.md"
            assert next(n for n in ir["nodes"] if n["field_path"] == "title")["value"] == title

            status, segments = _request_json(f"{base}/document/segments?id={quoted}")
            assert status == 200, segments
            assert segments["model"] == model
            assert segments["doc"] == "pagina"
            assert segments["payload"] == {"title": title}

        # Un selector con el tipo equivocado no abre el homónimo del otro modelo.
        status, missing = _request_json(f"{base}/document?id={quote('OtroDoc/pagina', safe='')}", expected_error=404)
        assert status == 404
        assert missing["ok"] is False
    finally:
        _stop(server, thread)


def test_segments_acepta_modelo_dos_puntos_y_ruta_y_el_ambiguo_da_candidatos(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    assert build_document_segments(store, str(tmp_path), "BetaDoc:pagina").model == "BetaDoc"
    assert build_document_segments(store, str(tmp_path), "alpha/pagina.md").model == "AlphaDoc"
    with pytest.raises(SLDBDocumentTargetError) as raised:
        build_document_segments(store, str(tmp_path), "pagina")
    assert sorted(raised.value.candidates) == ["AlphaDoc:pagina", "BetaDoc:pagina"]
    server, thread, base = _serve(store, tmp_path)
    try:
        for selector, model in (("AlphaDoc:pagina", "AlphaDoc"), ("beta/pagina.md", "BetaDoc")):
            status, segments = _request_json(f"{base}/document/segments?id={quote(selector, safe='')}")
            assert status == 200 and segments["model"] == model, segments
        status, body = _request_json(f"{base}/document/segments?id=pagina", expected_error=422)
        assert status == 422 and body["ok"] is False
        assert sorted(body["candidates"]) == ["AlphaDoc:pagina", "BetaDoc:pagina"]
        assert "AlphaDoc:pagina" in body["error"] and "BetaDoc:pagina" in body["error"]
    finally:
        _stop(server, thread)


def test_post_save_simple_y_por_lote_aceptan_tipo_nombre_con_homonimos(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base = _serve(store, tmp_path)
    try:
        status, body = _request_json(
            f"{base}/save",
            method="POST",
            payload={"doc": "BetaDoc/pagina", "payload": {"title": "Beta Nueva"}},
        )
        assert (status, body) == (200, {"ok": True, "doc": "BetaDoc/pagina"})
        assert strip_block((tmp_path / "beta" / "pagina.md").read_text(encoding="utf-8")) == "# Beta Nueva\n"
        assert strip_block((tmp_path / "alpha" / "pagina.md").read_text(encoding="utf-8")) == "# Pagina Alpha\n"

        status, body = _request_json(
            f"{base}/save",
            method="POST",
            payload={"changes": [
                {"id": "AlphaDoc/pagina", "action": "update", "model": "AlphaDoc",
                 "payload": {"title": "Alpha Nueva"}, "expected": {"title": "Pagina Alpha"}},
                {"id": "BetaDoc/pagina", "action": "update", "model": "BetaDoc",
                 "payload": {"title": "Beta del Lote"}, "expected": {"title": "Beta Nueva"}},
            ]},
        )
        assert status == 200, body
        assert body == {"ok": True, "saved": ["AlphaDoc/pagina", "BetaDoc/pagina"]}
        assert strip_block((tmp_path / "alpha" / "pagina.md").read_text(encoding="utf-8")) == "# Alpha Nueva\n"
        assert strip_block((tmp_path / "beta" / "pagina.md").read_text(encoding="utf-8")) == "# Beta del Lote\n"
    finally:
        _stop(server, thread)


def test_post_save_delete_con_tipo_nombre_borra_al_homonimo_correcto(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base = _serve(store, tmp_path)
    try:
        status, body = _request_json(
            f"{base}/save",
            method="POST",
            payload={"changes": [
                {"id": "BetaDoc/pagina", "action": "delete", "expected": {"title": "Pagina Beta"}},
            ]},
        )
        assert status == 200, body
        assert body == {"ok": True, "saved": ["BetaDoc/pagina"]}
        assert not (tmp_path / "beta" / "pagina.md").exists()
        assert strip_block((tmp_path / "alpha" / "pagina.md").read_text(encoding="utf-8")) == "# Pagina Alpha\n"

        status, doc = _request_json(f"{base}/document?id={quote('AlphaDoc/pagina', safe='')}")
        assert status == 200 and doc["payload"] == {"title": "Pagina Alpha"}
    finally:
        _stop(server, thread)
