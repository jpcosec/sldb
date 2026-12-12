"""`sldb --extension MODULE:FUNCTION <verb>`: a consumer package registers verbs on the CLI.

The CLI counterpart of the MCP extension point (`sldb mcp --extension`, tested in
`tests/mcp/test_extension.py`): a synthetic package registers its own top-level verbs,
and `sldb <verb>` runs them, with `--help` listing them and their arguments. The
built-in parser — and with it the command taxonomy — is unchanged without the flag.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

import pytest

from sldb.cli.extension import VerbRegistry, build_registry, take_extensions
from sldb.cli.main import main
from sldb.cli.parser import build_parser

SYNTHETIC = '''
def saludar(args):
    print(f"hola {args.nombre} x{args.veces} comando={args.command}")
    return 0


def eco(args):
    print(" ".join(args.parts))
    return 3


def register(verbs):
    verbs.add("saludar", saludar, help="Saluda a alguien.",
              configure=lambda p: (p.add_argument("--nombre", required=True),
                                   p.add_argument("--veces", type=int, default=1)))
    verbs.add("eco", eco, help="Repite las palabras.",
              configure=lambda p: p.add_argument("parts", nargs="+"))


def register_shadow(verbs):
    verbs.add("docs", lambda args: 0)
'''


@pytest.fixture()
def synthetic(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    (tmp_path / "example_cli_extension.py").write_text(SYNTHETIC, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    return "example_cli_extension:register"


def _choices(parser: argparse.ArgumentParser) -> set[str]:
    subs = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    return set(subs.choices)


def test_a_registered_verb_runs_through_main(synthetic, capsys) -> None:
    assert main(["--extension", synthetic, "saludar", "--nombre", "Ana", "--veces", "2"]) == 0
    assert capsys.readouterr().out == "hola Ana x2 comando=saludar\n"


def test_the_equals_form_and_a_repeatable_flag_register_more_verbs(synthetic, capsys) -> None:
    assert main([f"--extension={synthetic}", "eco", "uno", "dos"]) == 3
    assert capsys.readouterr().out == "uno dos\n"
    assert take_extensions(["--extension", "a:b", "--extension=c:d", "saludar"]) == (["a:b", "c:d"], ["saludar"])


def test_the_registered_verbs_join_the_help(synthetic, capsys) -> None:
    assert main(["--extension", synthetic, "saludar", "--help"]) == 0
    out = capsys.readouterr().out
    assert "--nombre" in out and "--veces" in out

    assert main(["--extension", synthetic, "--help"]) == 0
    out = capsys.readouterr().out
    assert "saludar" in out and "eco" in out and "Saluda a alguien" in out


def test_without_the_flag_the_built_in_parser_is_unchanged(synthetic) -> None:
    assert "saludar" not in _choices(build_parser())
    assert "saludar" in _choices(build_parser(extensions=[synthetic]))
    registry = build_registry([synthetic])
    assert registry.names() == ["saludar", "eco"]
    with pytest.raises(ValueError, match="registered twice"):
        registry.add("saludar", lambda args: 0)


def test_an_extension_that_does_not_exist_is_refused(synthetic, capsys) -> None:
    for spec in ("no_such_module_for_sldb:register", "example_cli_extension:no_such_function", "not-a-spec"):
        assert main(["--extension", spec, "saludar", "--nombre", "Ana"]) == 2
        assert spec.split(":")[0] in capsys.readouterr().err


def test_an_extension_cannot_shadow_a_built_in_verb(synthetic, capsys) -> None:
    assert main(["--extension", "example_cli_extension:register_shadow", "docs"]) == 2
    assert "docs" in capsys.readouterr().err


def test_a_missing_extension_value_is_refused(capsys) -> None:
    assert main(["--extension"]) == 2
    assert "--extension" in capsys.readouterr().err


def test_the_verb_runs_as_a_subprocess(synthetic, tmp_path: Path) -> None:
    module = synthetic.split(":")[0]
    assert tmp_path.joinpath(f"{module}.py").exists()
    env = {**os.environ, "PYTHONPATH": str(tmp_path) + os.pathsep + os.environ.get("PYTHONPATH", "")}
    done = subprocess.run(
        [sys.executable, "-m", "sldb", "--extension", synthetic, "saludar", "--nombre", "Ana"],
        capture_output=True, text=True, timeout=120, cwd=tmp_path, env=env,
    )
    assert done.returncode == 0, done.stderr
    assert done.stdout == "hola Ana x1 comando=saludar\n"


def test_a_registry_refuses_a_bad_verb() -> None:
    registry = VerbRegistry()
    with pytest.raises(ValueError, match="single word"):
        registry.add("two words", lambda args: 0)
    with pytest.raises(ValueError, match="not callable"):
        registry.add("saludar", None)  # type: ignore[arg-type]
