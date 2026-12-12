"""`sldb serve` tolera un documento inválido del store: entrega los sanos, nombra los
rechazados en `/graph` y deja abrir el rechazado con su error, sin tumbar el resto.

El documento inválido se trackea válido y después se rompe en disco (queda sin el título
que su modelo exige), como le pasa a una página editada a mano fuera de sldb.
"""

from __future__ import annotations

from pathlib import Path

from tests.store.test_cli_store import _doc_track
from tests.test_serve import _build_store, _request_json, _serve, _stop


def _store_with_invalid(tmp_path: Path) -> Path:
    store = _build_store(tmp_path)
    bad = tmp_path / "bad.md"
    bad.write_text("# Bad\n", encoding="utf-8")
    _doc_track(tmp_path, bad)
    bad.write_text("sin titulo\n", encoding="utf-8")
    return store


def test_graph_lista_los_sanos_y_nombra_los_rechazados(tmp_path: Path) -> None:
    store = _store_with_invalid(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/graph")
        assert status == 200
        assert [doc["id"] for doc in body["documents"]] == ["book"]
        assert body["unavailable"] == []
        assert len(body["invalid"]) == 1
        (rejected,) = body["invalid"]
        assert rejected["path"] == "bad.md"
        assert rejected["model"] == "SimpleBook"
        assert "title" in rejected["error"]
    finally:
        _stop(server, thread)


def test_document_sano_se_abre_aunque_haya_uno_invalido(tmp_path: Path) -> None:
    store = _store_with_invalid(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/document?id=book")
        assert status == 200
        assert body["id"] == "book"
        assert body["payload"] == {"title": "My Book"}

        status, body = _request_json(f"{base_url}/document/segments?id=book")
        assert status == 200
        assert body["doc"] == "book"
    finally:
        _stop(server, thread)


def test_document_rechazado_se_abre_con_su_error(tmp_path: Path) -> None:
    store = _store_with_invalid(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        for route in ("/document?id=bad", "/document/segments?id=bad"):
            status, body = _request_json(f"{base_url}{route}", expected_error=422)
            assert status == 422
            assert body["ok"] is False
            assert "bad.md" in body["error"]
            assert "title" in body["error"]
    finally:
        _stop(server, thread)


def test_graph_de_un_store_sano_no_declara_rechazados(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        status, body = _request_json(f"{base_url}/graph")
        assert status == 200
        assert body["invalid"] == []
        assert [doc["id"] for doc in body["documents"]] == ["book"]
    finally:
        _stop(server, thread)
