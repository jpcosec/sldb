"""`sldb bench` end to end on a throwaway git repo, and its guards on the work directory."""

import json
import subprocess
from types import SimpleNamespace

import pytest

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "tools"))

from sldb_bench.config import BenchConfig
from sldb_bench.desks import claim_workdir
from sldb_bench.__main__ import main


def _repo(path):
    path.mkdir()
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    (path / "README.md").write_text("# demo\n", encoding="utf-8")
    git = ["git", "-C", str(path), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run([*git, "add", "README.md"], check=True)
    subprocess.run([*git, "commit", "-q", "-m", "init"], check=True)
    return path


def test_bench_measures_cold_and_warm_and_cleans_its_workdir(tmp_path, capsys):
    source, work, out = _repo(tmp_path / "demo"), tmp_path / "work", tmp_path / "bench.json"
    argv = ["--desk", f"demo={source}", "--sibling", f"other={_repo(tmp_path / 'other')}", "--ops", "sldb-help,deskops-help", "--deskops", "/bin/true",
            "--workdir", str(work), "--output", str(out)]
    assert main(argv) == 0
    payload = json.loads(out.read_text(encoding="utf-8"))
    assert {(r["op"], r["mode"]) for r in payload["summary"]} == {(o, m) for o in ("sldb-help", "deskops-help") for m in ("cold", "warm")}
    assert all(r["rc"] == 0 for r in payload["results"])
    assert payload["meta"]["desks"]["demo"]["sha"] != "unknown" and "other" in payload["meta"]["desks"]
    assert {r["desk"] for r in payload["results"]} == {"-"}
    assert "| - | sldb-help | cold |" in capsys.readouterr().out
    assert not work.exists()


def test_bench_refuses_a_foreign_non_empty_workdir(tmp_path):
    (tmp_path / "keep.txt").write_text("mine", encoding="utf-8")
    with pytest.raises(ValueError, match="not a bench workdir"):
        claim_workdir(tmp_path)


def test_bench_rejects_desk_names_that_are_not_one_plain_segment(tmp_path):
    args = SimpleNamespace(desk=["../x=/tmp"], workdir=str(tmp_path), deskops="/bin/true", ops=None,
                           modes="cold", repeat=1, timeout=1.0, keep=False, touch=None, sibling=None)
    with pytest.raises(ValueError, match="plain NAME"):
        BenchConfig.from_args(args)


def test_warm_build_check_is_primed_by_stores_update_not_by_another_rebuild(tmp_path, monkeypatch):
    from sldb_bench import runner as runner_module
    from sldb_bench.runner import BenchRunner
    seen = []
    monkeypatch.setattr(runner_module, "run_measured", lambda argv, *a: seen.append(argv[3:]) or {"rc": 0})
    config = BenchConfig(desks={"d": tmp_path}, workdir=tmp_path / "w", deskops="/bin/true", ops=("build-check",), modes=("warm",))
    BenchRunner(config, {"d": tmp_path}).run()
    assert seen == [["stores", "update"], ["stores", "build", "--check"]]
