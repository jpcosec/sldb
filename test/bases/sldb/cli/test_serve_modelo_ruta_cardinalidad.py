"""Un modelo declara `__path_pattern__` y `__cardinality__`; serve los expone
por modelo (detalle y esquema) y POST /save con action create acepta `path` y respeta el patrón.
"""

from __future__ import annotations

import json
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest
from pydantic import Field

from sldb.cli import main as cli_main
from sldb.cli.serve.http_server import build_handler
from sldb.models.structured_doc import StructuredNLDoc

JSON_HEADERS = {"Content-Type": "application/json"}
_MODULE = "kb_ruta_cardinalidad"


def _build_store(tmp_path: Path) -> tuple[Path, str]:
    (tmp_path / f"{_MODULE}.py").write_text(
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n"
        "class Pagina(StructuredNLDoc):\n"
        '    __path_pattern__ = "paginas/{name}.md"\n'
        '    __cardinality__ = "many"\n'
        '    __template__ = "# \\u2e22rev\\u2022title\\u2e25"\n'
        '    title: str = Field(description="Title.")\n\n'
        "class Negocio(StructuredNLDoc):\n"
        '    __path_pattern__ = "negocio.md"\n'
        '    __cardinality__ = "one"\n'
        '    __template__ = "# \\u2e22rev\\u2022title\\u2e25"\n'
        '    title: str = Field(description="Title.")\n\n'
        "class Pelada(StructuredNLDoc):\n"
        '    __template__ = "# \\u2e22rev\\u2022title\\u2e25"\n'
        '    title: str = Field(description="Title.")\n',
        encoding="utf-8",
    )
    cli_main(["stores", "init", "--path", str(tmp_path)])
    for model in ("Pagina", "Negocio", "Pelada"):
        cli_main(["models", "add", f"{_MODULE}:{model}", "--store", str(tmp_path / ".sldb"), "--pythonpath", str(tmp_path)])
    return tmp_path / ".sldb", str(tmp_path)


def _serve(store: Path, pythonpath: str):
    server = ThreadingHTTPServer(("127.0.0.1", 0), build_handler(str(store), pythonpath, cors=False))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread, f"http://127.0.0.1:{server.server_address[1]}"


def _stop(server, thread) -> None:
    server.shutdown()
    server.server_close()
    thread.join(timeout=5)


def _request(url: str, *, method: str = "GET", payload: dict | None = None, expected_error: int | None = None):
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


def test_el_atributo_de_clase_declara_patron_y_cardinalidad() -> None:
    assert StructuredNLDoc.__path_pattern__ == ""
    assert StructuredNLDoc.__cardinality__ == "many"

    class Pagina(StructuredNLDoc):
        __path_pattern__ = "paginas/{name}.md"
        __cardinality__ = "many"
        title: str = Field(description="Title.")

    assert Pagina.expanded_path("servicios") == "paginas/servicios.md"
    assert Pagina.expanded_path("Pagina/servicios") == "paginas/servicios.md"

    class ConCampo(StructuredNLDoc):
        __path_pattern__ = "servicios/{nombre}.md"
        nombre: str = Field(description="Nombre.")
        title: str = Field(description="Title.")

    assert ConCampo.expanded_path("x", {"nombre": "horario"}) == "servicios/horario.md"
    with pytest.raises(ValueError, match="nombre"):
        ConCampo.expanded_path("x", {})

    with pytest.raises(TypeError, match="__cardinality__"):

        class Mala(StructuredNLDoc):
            __cardinality__ = "pocas"  # type: ignore[assignment]
            title: str = Field(description="Title.")


def test_serve_expone_patron_y_cardinalidad_por_modelo(tmp_path: Path) -> None:
    store, pythonpath = _build_store(tmp_path)
    server, thread, base = _serve(store, pythonpath)
    try:
        status, detail = _request(f"{base}/models/detail?model=Pagina")
        assert status == 200 and detail["ok"] is True
        assert detail["model"]["path_pattern"] == "paginas/{name}.md"
        assert detail["model"]["cardinality"] == "many"

        status, schema = _request(f"{base}/schema")
        assert status == 200
        by_id = {model["id"]: model for model in schema["models"]}
        assert (by_id["Negocio"]["path_pattern"], by_id["Negocio"]["cardinality"]) == ("negocio.md", "one")
        assert (by_id["Pelada"]["path_pattern"], by_id["Pelada"]["cardinality"]) == ("", "many")
    finally:
        _stop(server, thread)


def test_save_create_respeta_el_patron_y_acepta_path(tmp_path: Path) -> None:
    store, pythonpath = _build_store(tmp_path)
    server, thread, base = _serve(store, pythonpath)
    try:
        # Sin path: el patrón coloca el archivo, aunque el store esté vacío para el modelo.
        status, body = _request(f"{base}/save", method="POST", payload={"changes": [
            {"id": "servicios", "action": "create", "model": "Pagina", "payload": {"title": "Servicios"}},
        ]})
        assert status == 200, body
        assert (tmp_path / "paginas" / "servicios.md").exists()

        # Con path: se acepta si es el que el patrón produce.
        status, body = _request(f"{base}/save", method="POST", payload={"changes": [
            {"id": "horario", "action": "create", "model": "Pagina", "path": "paginas/horario.md", "payload": {"title": "Horario"}},
        ]})
        assert status == 200, body
        assert (tmp_path / "paginas" / "horario.md").exists()

        # Un path que no respeta el patrón se rechaza y no escribe nada.
        status, body = _request(f"{base}/save", method="POST", expected_error=400, payload={"changes": [
            {"id": "suelto", "action": "create", "model": "Pagina", "path": "suelto.md", "payload": {"title": "Suelto"}},
        ]})
        assert status == 400 and body["ok"] is False
        assert "paginas/suelto.md" in body["error"]
        assert not (tmp_path / "suelto.md").exists()
        assert not (tmp_path / "paginas" / "suelto.md").exists()
    finally:
        _stop(server, thread)


def test_save_create_cardinalidad_one_solo_admite_un_documento(tmp_path: Path) -> None:
    store, pythonpath = _build_store(tmp_path)
    server, thread, base = _serve(store, pythonpath)
    try:
        status, body = _request(f"{base}/save", method="POST", payload={"changes": [
            {"id": "negocio", "action": "create", "model": "Negocio", "payload": {"title": "Negocio"}},
        ]})
        assert status == 200, body
        assert (tmp_path / "negocio.md").exists()

        status, body = _request(f"{base}/save", method="POST", expected_error=409, payload={"changes": [
            {"id": "otro", "action": "create", "model": "Negocio", "payload": {"title": "Otro"}},
        ]})
        assert status == 409 and body["ok"] is False
        assert "Negocio" in body["error"]
    finally:
        _stop(server, thread)
