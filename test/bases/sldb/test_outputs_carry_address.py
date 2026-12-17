"""Every JSON output that names a document by export id also carries its address (AD07, outputs).

During the transition agreed with the consumers (specIR, graph_ui), `export_id` stays and
`address` (`st/Model/name`, `store:st/Model/name`) comes with it; consumers move to `address`
and sldb retires `export_id` later (AD09).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import quote

import pytest

sys.path.insert(0, str(Path(__file__).parent / "cli"))

import sldb.api as api  # noqa: E402
from sldb.cli import main as cli_main  # noqa: E402
from test_serve_tipo_nombre import _MODULE, _build_store, _request_json, _serve, _stop  # noqa: E402
from test_cli_store import _STORE_ARGS  # noqa: E402


@pytest.fixture
def store(tmp_path: Path):
    yield _build_store(tmp_path)
    sys.modules.pop(_MODULE, None)


def _carries_address(rows: list[dict]) -> None:
    assert rows
    for row in rows:
        assert row["address"] == api.doc_node_id(row["export_id"]), row


def test_api_and_cli_select_rows_carry_address(store: Path, tmp_path: Path, capsys):
    _carries_address(api.select_documents(store, {}))
    capsys.readouterr()
    assert cli_main(["docs", "select", "--format", "json"] + _STORE_ARGS(tmp_path)) == 0
    printed = json.loads(capsys.readouterr().out)
    _carries_address(printed if isinstance(printed, list) else printed.get("documents") or printed.get("rows") or [])


def test_serve_outputs_carry_address(store: Path, tmp_path: Path):
    server, thread, base = _serve(store, tmp_path)
    try:
        status, selected = _request_json(f"{base}/docs/select")
        assert status == 200
        _carries_address(selected["documents"])
        for route in ("/document", "/document/segments"):
            status, doc = _request_json(f"{base}{route}?id={quote('AlphaDoc:pagina', safe='')}")
            assert status == 200 and doc["address"] == "st/AlphaDoc/pagina", (route, doc)
    finally:
        _stop(server, thread)


def test_mcp_outputs_carry_address(store: Path):
    from sldb.mcp.read.tools import ReadTools

    tools = ReadTools(store)
    answer = tools.select_documents()
    _carries_address(answer.get("items") or answer.get("documents") or [])
    assert tools.read_document("AlphaDoc:pagina")["address"] == "st/AlphaDoc/pagina"


def test_view_rows_and_their_neighbours_carry_address():
    from sldb.views.view_rows import row_of

    row = row_of({"export_id": "AlphaDoc:pagina", "model": "AlphaDoc", "name": "pagina", "path": "p.md"}, ["*"], {})
    assert row["address"] == "st/AlphaDoc/pagina"
    linked = row_of({"export_id": "otro:AlphaDoc:pagina", "model": "AlphaDoc", "name": "pagina", "path": "p.md"}, ["*"], {})
    assert linked["address"] == "otro:st/AlphaDoc/pagina"


def test_mcp_names_a_document_that_is_not_a_view_by_its_address(store: Path):
    from sldb.mcp.read.views import resolve_document_view

    answer = resolve_document_view(store, "AlphaDoc:pagina", {"export_id": "AlphaDoc:pagina", "model": "AlphaDoc", "name": "pagina"})
    assert answer["found"] is False and answer["address"] == "st/AlphaDoc/pagina"
