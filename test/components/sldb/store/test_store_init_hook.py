"""`sldb stores init` instala un hook pre-commit que rechaza commitear un documento trackeado
editado a mano (sin pasar por sldb); el mismo cambio hecho con la CLI de sldb pasa.

El hook instalado antes por el usuario se conserva y se ejecuta tras el chequeo de sldb, y
re-correr `stores init` reinstala el hook sin duplicarlo.
"""
from __future__ import annotations

import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

from sldb.api import add_model, create_document
from sldb.stores.init_hook import MARKER
from sldb.cli import main as cli

MODULE = "sldb_hook_test_models"
MODELS_SOURCE = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class NoteDoc(StructuredNLDoc):
    __template__ = """# ⸢rev•title⸥

## Body

⸢rev•body⸥
""".strip()
    title: str = Field(description="Title.")
    body: str = Field(description="Body.")
'''


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "PATH": str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]}
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, env=env)


def _repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    assert _git(root, "init", "-q", "-b", "main").returncode == 0
    _git(root, "config", "user.email", "t@t")
    _git(root, "config", "user.name", "T")
    (root / f"{MODULE}.py").write_text(MODELS_SOURCE, encoding="utf-8")
    return root


@pytest.fixture
def store_repo(tmp_path: Path):
    root = _repo(tmp_path)
    assert cli(["stores", "init", "--path", str(root)]) == 0
    store = root / ".sldb"
    add_model(store, f"{MODULE}:NoteDoc", str(root))
    create_document(store, "NoteDoc", root / "note.md", {"title": "Hello", "body": "Start."}, "note", str(root))
    yield root, store
    sys.modules.pop(MODULE, None)


def _commit(root: Path, message: str) -> subprocess.CompletedProcess:
    _git(root, "add", "-A")
    return _git(root, "commit", "-q", "-m", message)


def test_init_installs_the_hook_and_it_rejects_a_hand_edit(store_repo):
    root, _store = store_repo
    hook = root / ".git" / "hooks" / "pre-commit"
    assert hook.is_file() and MARKER in hook.read_text(encoding="utf-8")
    assert hook.stat().st_mode & stat.S_IXUSR
    assert _commit(root, "base").returncode == 0

    note = root / "note.md"
    note.write_text(note.read_text(encoding="utf-8").replace("Start.", "Hand edited."), encoding="utf-8")
    refused = _commit(root, "hand edit")
    assert refused.returncode != 0
    assert "note.md" in refused.stderr and "changed without sldb" in refused.stderr
    assert "sldb docs replace" in refused.stderr and "sldb stores update" in refused.stderr


def test_the_same_change_through_the_cli_passes(store_repo):
    root, store = store_repo
    assert _commit(root, "base").returncode == 0
    assert cli(["docs", "replace", "note", "--old", "Start.", "--new", "Via CLI.",
                "--store", str(store), "--pythonpath", str(root)]) == 0
    assert _commit(root, "via cli").returncode == 0
    assert "Via CLI." in (root / "note.md").read_text(encoding="utf-8")


def test_a_foreign_hook_is_preserved_and_still_runs(tmp_path):
    root = _repo(tmp_path)
    hooks = root / ".git" / "hooks"
    foreign = hooks / "pre-commit"
    foreign.write_text("#!/bin/sh\ntouch foreign-ran\n", encoding="utf-8")
    foreign.chmod(0o755)

    assert cli(["stores", "init", "--path", str(root)]) == 0
    assert MARKER in foreign.read_text(encoding="utf-8")
    assert (hooks / "pre-commit.sldb-backup").read_text(encoding="utf-8") == "#!/bin/sh\ntouch foreign-ran\n"

    # Re-running `stores init` reinstalls ours without duplicating or losing the foreign one.
    assert cli(["stores", "init", "--path", str(root)]) == 0
    assert foreign.read_text(encoding="utf-8").count(MARKER) == 1
    assert (hooks / "pre-commit.sldb-backup").read_text(encoding="utf-8") == "#!/bin/sh\ntouch foreign-ran\n"

    (root / "hello.txt").write_text("hi\n", encoding="utf-8")
    assert _commit(root, "hello").returncode == 0
    assert (root / "foreign-ran").exists()
