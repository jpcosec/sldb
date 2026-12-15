"""Caja negra de la CLI nueva (`python -m sldb.cli.primcli`): cliente fino, sin operaciones propias.

El catálogo manda: los comandos son exactamente las primitivas de
`contracts/primitive_catalog.json` y cada comando se resuelve en una sola
llamada a la primitiva homónima (un espía lo cuenta). Contra un store
sintético real, una lectura y una escritura por la CLI se ven en el store, y
el sobre del servidor sale tal cual con su clase de salida como código.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "components"))
sys.path.insert(0, str(ROOT / "bases"))
sys.path.insert(0, str(ROOT / "test" / "bases" / "sldb" / "mcp"))

from sldb.cli.primcli import COMMANDS, main  # noqa: E402
from sldb.cli.primcli.main import build_parser  # noqa: E402


def catalog_names() -> list[str]:
    data = json.loads((ROOT / "contracts" / "primitive_catalog.json").read_text(encoding="utf-8"))
    return [row["name"] for row in data["primitives"]]


def parser_commands() -> list[str]:
    subs = next(a for a in build_parser()._actions if hasattr(a, "choices") and a.dest == "command")
    return list(subs.choices)


class SpyClient:
    def __init__(self, calls: list, seen: dict) -> None:
        self.calls, self.seen = calls, seen

    def call(self, name: str, request: dict) -> dict:
        self.calls.append((name, request))
        return {"ok": True, "command": name, "data": {"echo": request}}


def spy_factory(calls: list, seen: dict):
    def factory(store, level=0, actor=None):
        seen.update(store=store, level=level, actor=actor)
        return SpyClient(calls, seen)

    return factory


def test_commands_are_exactly_the_catalog_primitives() -> None:
    assert catalog_names() == list(COMMANDS)
    assert sorted(parser_commands()) == sorted(catalog_names())
    assert len(catalog_names()) == 24


@pytest.mark.parametrize("name", catalog_names())
def test_each_command_is_one_call_to_its_primitive(name: str, capsys) -> None:
    calls, seen = [], {}
    code = main(["--store", "some/.sldb", name, '{"doc": "Item:i0"}'], client_factory=spy_factory(calls, seen))
    assert code == 0
    assert calls == [(name, {"doc": "Item:i0"})]
    assert seen == {"store": "some/.sldb", "level": 0, "actor": None}
    assert json.loads(capsys.readouterr().out)["command"] == name


def test_arg_fields_are_typed_and_win_over_the_base_json(capsys) -> None:
    calls = []
    code = main(
        ["--store", "s/.sldb", "--level", "2", "--actor", "me", "navigate",
         '{"from": "Stage:open", "depth": 1}', "--arg", "depth=2", "--arg", 'follow=["moves_to"]', "--arg", "where=owner"],
        client_factory=spy_factory(calls, {}),
    )
    assert code == 0
    assert calls == [("navigate", {"from": "Stage:open", "depth": 2, "follow": ["moves_to"], "where": "owner"})]


def test_input_file_and_dash_are_the_request(capsys, tmp_path) -> None:
    path = tmp_path / "request.json"
    path.write_text('{"doc": "Item:i1"}', encoding="utf-8")
    calls = []
    assert main(["--store", "s/.sldb", "documents_read", "--input", str(path)], client_factory=spy_factory(calls, {})) == 0
    assert calls == [("documents_read", {"doc": "Item:i1"})]


def test_bad_json_is_usage_and_calls_nothing(capsys) -> None:
    calls = []
    code = main(["--store", "s/.sldb", "documents_read", "not json"], client_factory=spy_factory(calls, {}))
    assert code == 6
    assert calls == []
    assert "primcli:" in capsys.readouterr().err


def test_a_non_object_request_is_usage_and_calls_nothing() -> None:
    calls = []
    assert main(["--store", "s/.sldb", "documents_read", "[1, 2]"], client_factory=spy_factory(calls, {})) == 6
    assert calls == []


@pytest.fixture(scope="module")
def prim_store(tmp_path_factory) -> Path:
    from mcp_world import MODULE, build

    root = tmp_path_factory.mktemp("primcli-world") / "world"
    build(root)
    yield root / ".sldb"
    sys.path[:] = [p for p in sys.path if p != str(root)]
    sys.modules.pop(MODULE, None)


def run_cli(*argv: str) -> tuple[int, dict]:
    import io
    import contextlib

    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = main(list(argv))
    return code, json.loads(out.getvalue())


def test_against_a_real_store_read_patch_and_level_refusal(prim_store: Path) -> None:
    code, envelope = run_cli("--store", str(prim_store), "documents_read", "--arg", "doc=Item:i0")
    assert code == 0 and envelope["command"] == "documents_read"
    assert envelope["data"]["payload"]["title"] == "Item 0"

    refused_code, refused = run_cli("--store", str(prim_store), "documents_patch", "--arg", "doc=Item:i0", "--arg", "set={\"owner\": \"nobody\"}")
    assert refused_code == 6 and refused["ok"] is False and refused["exit"] == 6

    code, patched = run_cli(
        "--store", str(prim_store), "--level", "1", "documents_patch",
        "--arg", "doc=Item:i0", "--arg", 'set={"owner": "prim-team"}',
    )
    assert code == 0 and patched["data"]["changed"] == ["owner"]
    _, after = run_cli("--store", str(prim_store), "documents_read", "--arg", "doc=Item:i0")
    assert after["data"]["payload"]["owner"] == "prim-team"


def test_black_box_subprocess(prim_store: Path) -> None:
    env = {**os.environ, "PYTHONPATH": os.pathsep.join([str(ROOT / "components"), str(ROOT / "bases")])}
    done = subprocess.run(
        [sys.executable, "-m", "sldb.cli.primcli", "--store", str(prim_store), "documents_read", "--arg", "doc=Item:i2"],
        cwd=prim_store.parent, env=env, capture_output=True, text=True, timeout=120,
    )
    assert done.returncode == 0, done.stderr
    envelope = json.loads(done.stdout)
    assert envelope["ok"] is True and envelope["data"]["payload"]["title"] == "Item 2"
