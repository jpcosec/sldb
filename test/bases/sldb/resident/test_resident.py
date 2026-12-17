"""The resident and its thin client (`sldb.resident`): a command run through a resident prints,
exits and reads exactly as the same command run in process; one resident per socket; it exits
when idle, on SIGTERM, and when the code it loaded changes on disk.

Each test runs a tiny app (`resapp`, written to a temporary directory) through a runner script
in a subprocess, so the client hands the resident real descriptors (pipes)."""

from __future__ import annotations

import os
import shutil
import signal
import subprocess
import sys
import tempfile
import textwrap
import time
from pathlib import Path

import pytest

SRC = os.pathsep.join([str(Path(__file__).resolve().parents[4] / "components"), str(Path(__file__).resolve().parents[4] / "bases")])

APP = textwrap.dedent(
    """
    import os, subprocess, sys

    def main(argv=None):
        args = sys.argv[1:] if argv is None else argv
        what = args[0] if args else "print"
        if what == "print":
            print("out", args[1:], os.getcwd() == os.environ.get("EXPECT_CWD"))
            print("err", os.environ.get("RESAPP_VALUE"), file=sys.stderr)
            return 0
        if what == "code":
            return int(args[1])
        if what == "exit-message":
            sys.exit("bye")
        if what == "raise":
            raise RuntimeError("boom")
        if what == "stdin":
            print(sys.stdin.read().upper(), end="")
            return 0
        if what == "child":
            sys.stdout.write("parent\\n"); sys.stdout.flush()
            subprocess.run([sys.executable, "-c", "print('child')"], check=True)
            return 0
        if what == "pid":
            print(os.getpid())
            return 0
        if what == "store-marker":
            from pathlib import Path
            try:
                print(Path(".sldb/marker").read_text(encoding="utf-8").strip())
            except OSError:
                print("none")
            return 0
        return 9
    """
)

RUNNER = textwrap.dedent(
    """
    import os, sys
    from sldb.resident import client
    from sldb.resident.roots import store_root

    code = client.forward("resapp", "resapp:main", sys.argv[1:], store_root(os.getcwd()), [os.environ["RESAPP_DIR"]])
    if code is None:
        from resapp import main
        raise SystemExit(main())
    raise SystemExit(code)
    """
)


@pytest.fixture
def app(tmp_path):
    """A project root with `.git` and `.sldb` (short, so its socket fits in `.sldb_cache`), the
    app package and the runner."""
    root = Path(tempfile.mkdtemp(prefix="res"))
    (root / ".git").mkdir(parents=True)
    (root / ".sldb").mkdir()
    code = tmp_path / "code"
    (code / "resapp").mkdir(parents=True)
    (code / "resapp" / "__init__.py").write_text(APP, encoding="utf-8")
    (tmp_path / "runner.py").write_text(RUNNER, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != "SLDB_NO_RESIDENT"}
    env.update(PYTHONPATH=os.pathsep.join([str(SRC), str(code)]), RESAPP_DIR=str(code / "resapp"),
               EXPECT_CWD=str(root), RESAPP_VALUE="v1", SLDB_RESIDENT_IDLE="30")
    yield root, tmp_path / "runner.py", env, code / "resapp"
    _stop_residents(root)
    shutil.rmtree(root, ignore_errors=True)


def _run(root, runner, env, *args, stdin=""):
    done = subprocess.run([sys.executable, str(runner), *args], cwd=root, env=env, input=stdin, capture_output=True, text=True, timeout=60)
    return done.returncode, done.stdout, done.stderr


def _sockets(root):
    return sorted((root / ".sldb_cache" / "resident").glob("*.sock"))


def _wait_for_socket(root, timeout=30.0):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if _sockets(root):
            return _sockets(root)[0]
        time.sleep(0.05)
    raise AssertionError("no resident started")


def _resident_pids(root):
    found = subprocess.run(["pgrep", "-f", f"sldb[.]resident[.]start --socket {root}"], capture_output=True, text=True)
    return [int(p) for p in found.stdout.split()]


def _stop_residents(root):
    """Stop every resident of `root` and wait until none is left: a test must not leave a
    resident behind, not even briefly (it would still answer for a store at this path)."""
    for pid in _resident_pids(root):
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    end = time.monotonic() + 10
    while _resident_pids(root) and time.monotonic() < end:
        time.sleep(0.05)
    for pid in _resident_pids(root):
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    end = time.monotonic() + 10
    while _resident_pids(root) and time.monotonic() < end:
        time.sleep(0.05)


def _warm(root, runner, env):
    _run(root, runner, env, "print")
    _wait_for_socket(root)


CASES = [("print", "a", "b"), ("code", "3"), ("code", "0"), ("exit-message",), ("child",), ("unknown",)]


def test_disabled_runs_in_process(app):
    root, runner, env, _ = app
    env = {**env, "SLDB_NO_RESIDENT": "1"}
    assert _run(root, runner, env, "print", "x")[0] == 0
    time.sleep(0.3)
    assert not (root / ".sldb_cache").exists()


def test_no_store_runs_in_process(app, tmp_path):
    _, runner, env, _ = app
    bare = tmp_path / "bare"
    (bare / ".git").mkdir(parents=True)
    env = {**env, "EXPECT_CWD": str(bare)}
    assert _run(bare, runner, env, "print")[:2] == (0, "out [] True\n")
    assert not (bare / ".sldb_cache").exists()


@pytest.mark.parametrize("args", CASES)
def test_resident_output_is_identical_to_in_process(app, args):
    root, runner, env, _ = app
    _warm(root, runner, env)
    in_process = _run(root, runner, {**env, "SLDB_NO_RESIDENT": "1"}, *args)
    resident = _run(root, runner, env, *args)
    assert resident == in_process


def test_resident_reads_the_clients_stdin_env_and_cwd(app):
    root, runner, env, _ = app
    _warm(root, runner, env)
    assert _run(root, runner, env, "stdin", stdin="hola\n") == (0, "HOLA\n", "")
    sub = root / "sub"
    sub.mkdir()
    code, out, err = _run(sub, runner, {**env, "RESAPP_VALUE": "v2", "EXPECT_CWD": str(sub)}, "print")
    assert (code, out, err) == (0, "out [] True\n", "err v2\n")


def test_exception_exits_1_with_its_traceback(app):
    root, runner, env, _ = app
    _warm(root, runner, env)
    in_process = _run(root, runner, {**env, "SLDB_NO_RESIDENT": "1"}, "raise")
    resident = _run(root, runner, env, "raise")
    assert resident[0] == in_process[0] == 1
    assert resident[2].splitlines()[-1] == in_process[2].splitlines()[-1] == "RuntimeError: boom"


def test_commands_run_in_one_resident(app):
    root, runner, env, _ = app
    _warm(root, runner, env)
    pids = {_run(root, runner, env, "pid")[1] for _ in range(3)}
    assert len(pids) == 1
    assert _resident_pids(root) == [int(pids.pop())]


def test_a_second_resident_for_the_same_socket_exits(app):
    root, runner, env, _ = app
    _warm(root, runner, env)
    socket_path = _sockets(root)[0]
    second = subprocess.run([sys.executable, "-m", "sldb.resident.start", "--socket", str(socket_path), "--entry", "resapp:main"],
                            env=env, capture_output=True, text=True, timeout=30)
    assert second.returncode == 0
    assert len(_resident_pids(root)) == 1


def test_idle_resident_exits_and_removes_its_socket(app):
    root, runner, env, _ = app
    _warm(root, runner, {**env, "SLDB_RESIDENT_IDLE": "1"})
    end = time.monotonic() + 20
    while (_sockets(root) or _resident_pids(root)) and time.monotonic() < end:
        time.sleep(0.1)
    assert not _sockets(root)
    assert not _resident_pids(root)


def test_a_resident_outlives_the_polls_where_nobody_calls(app):
    root, runner, env, _ = app
    _warm(root, runner, env)
    first = _resident_pids(root)
    time.sleep(2.5)  # more than two polls of one second, far less than its 30 s of idle
    assert first and _resident_pids(root) == first


def test_changed_code_is_never_served(app):
    root, runner, env, package = app
    _warm(root, runner, env)
    first = _resident_pids(root)
    source = package / "__init__.py"
    source.write_text(source.read_text(encoding="utf-8").replace('print("out"', 'print("newer"'), encoding="utf-8")
    # The stale resident answers STALE and exits; the command runs in process with the new code
    # (a new length too: a .pyc is checked against the source size and its mtime in seconds).
    assert _run(root, runner, env, "print")[1] == "newer [] True\n"
    _wait_for_socket(root)
    end = time.monotonic() + 30
    while (not _resident_pids(root) or _resident_pids(root) == first) and time.monotonic() < end:
        time.sleep(0.05)
    assert _resident_pids(root) and _resident_pids(root) != first
    assert _run(root, runner, env, "print")[1] == "newer [] True\n"


def test_a_replaced_store_is_not_served_by_the_old_resident(app):
    root, runner, env, _ = app
    (root / ".sldb" / "marker").write_text("old\n", encoding="utf-8")
    _warm(root, runner, env)
    assert _run(root, runner, env, "store-marker") == (0, "old\n", "")
    [first] = _resident_pids(root)
    # The same path gets a new store (pytest reusing a tmp path): the old resident must
    # notice on the next request, answer STALE and exit; the command runs in process
    # against the new store and a fresh resident takes over.
    shutil.rmtree(root / ".sldb")
    (root / ".sldb").mkdir()
    (root / ".sldb" / "marker").write_text("new\n", encoding="utf-8")
    assert _run(root, runner, env, "store-marker") == (0, "new\n", "")
    end = time.monotonic() + 30
    while (not _resident_pids(root) or _resident_pids(root) == [first]) and time.monotonic() < end:
        time.sleep(0.05)
    assert _resident_pids(root) and _resident_pids(root) != [first]
    assert _run(root, runner, env, "store-marker") == (0, "new\n", "")


def test_a_resident_exits_when_its_store_is_deleted(app):
    root, runner, env, _ = app
    _warm(root, runner, env)
    assert _resident_pids(root)
    shutil.rmtree(root / ".sldb")
    end = time.monotonic() + 20
    while _resident_pids(root) and time.monotonic() < end:
        time.sleep(0.05)
    assert not _resident_pids(root)


def test_sigterm_stops_the_resident(app):
    root, runner, env, _ = app
    _warm(root, runner, env)
    [pid] = _resident_pids(root)
    os.kill(pid, signal.SIGTERM)
    end = time.monotonic() + 20
    while _resident_pids(root) and time.monotonic() < end:
        time.sleep(0.05)
    assert not _resident_pids(root)
    assert not _sockets(root)


def test_the_client_imports_neither_pydantic_nor_the_library():
    probe = "import sys, sldb.resident.client, sldb.resident.cli; print(sorted(m for m in sys.modules if m.split('.')[0] in ('pydantic', 'yaml', 'markdown_it') or m.startswith(('sldb.api', 'sldb.core', 'sldb.store', 'sldb.cli'))))"
    done = subprocess.run([sys.executable, "-c", probe], env={**os.environ, "PYTHONPATH": str(SRC)}, capture_output=True, text=True, check=True)
    assert done.stdout.strip() == "[]"


def test_root_is_a_namespace_without_reexports():
    from importlib import import_module

    sldb = import_module("sldb")
    assert sldb.__file__ is None  # paquete namespace: sin `__init__.py` de raíz
    from sldb.core.renderer import SLDBRenderer
    from sldb.core.renderer_engine.config import configure  # noqa: F401
    from sldb.models.structured_doc import StructuredNLDoc

    assert StructuredNLDoc.__name__ == "StructuredNLDoc"
    with pytest.raises(AttributeError):
        sldb.StructuredNLDoc  # noqa: B018
    with pytest.raises(AttributeError):
        sldb.not_a_name  # noqa: B018
