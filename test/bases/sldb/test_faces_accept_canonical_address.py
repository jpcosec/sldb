"""Every face takes the canonical address of a document as an argument (AD07, input).

`st/Model/name` names the same document as `Model:name` in the CLI, `sldb serve` and
`sldb mcp` (read tools and primitives). Two homonyms in two models check that the address
picks its own model, not the first name that matches.
"""

from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import quote

import pytest

sys.path.insert(0, str(Path(__file__).parent / "cli"))

from sldb.cli import main as cli_main  # noqa: E402
from test_serve_tipo_nombre import _MODULE, _build_store, _request_json, _serve, _stop  # noqa: E402
from test_cli_store import _STORE_ARGS  # noqa: E402

CANONICAL = (("st/AlphaDoc/pagina", "AlphaDoc"), ("st/BetaDoc/pagina", "BetaDoc"))


@pytest.fixture
def store(tmp_path: Path):
    yield _build_store(tmp_path)
    sys.modules.pop(_MODULE, None)


def test_cli_document_arguments_take_the_canonical_address(store: Path, tmp_path: Path, capsys):
    for address, model in CANONICAL:
        capsys.readouterr()
        assert cli_main(["docs", "exists", address] + _STORE_ARGS(tmp_path)) == 0, address
        assert "missing" not in capsys.readouterr().out
        assert cli_main(["docs", "show", address, "--format", "json"] + _STORE_ARGS(tmp_path) + ["--pythonpath", str(tmp_path)]) == 0, address
        assert model in capsys.readouterr().out
        for command in (["ast", "show", address], ["sections", "show", address]):
            assert cli_main(command + _STORE_ARGS(tmp_path) + ["--pythonpath", str(tmp_path)]) == 0, (command, capsys.readouterr())


def test_serve_document_takes_the_canonical_address(store: Path, tmp_path: Path):
    server, thread, base = _serve(store, tmp_path)
    try:
        for address, model in CANONICAL:
            status, doc = _request_json(f"{base}/document?id={quote(address, safe='')}")
            assert status == 200 and doc["model_name"] == model, doc
    finally:
        _stop(server, thread)


def test_mcp_reads_a_document_by_its_canonical_address(store: Path, tmp_path: Path):
    from sldb.mcp.read.tools import ReadTools
    from sldb.mcp.primitives.doc_refs import doc_ref

    tools = ReadTools(store)
    for address, model in CANONICAL:
        answer = tools.read_document(address)
        assert answer["found"] is True and answer["model"] == model, answer
        assert answer["address"] == address
        assert doc_ref({"doc": address}) == (model, "pagina")
