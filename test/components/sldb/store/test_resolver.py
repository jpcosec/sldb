import shutil
import subprocess
from pathlib import Path

import pytest

from sldb.store.resolver import ancestor_stores, find_project_store, global_store_path, find_local_store
from sldb.store.layout import store_index_path


def test_global_store_path():
    assert global_store_path() == Path.home() / ".sldb"


def test_find_local_store_in_start_dir(tmp_path):
    store = tmp_path / ".sldb"
    store.mkdir()
    (store / "store_index.yaml").write_text("stores: []\nmodels: []\nhash_a: ''\n")
    assert find_local_store(tmp_path) == store


def test_find_local_store_in_parent(tmp_path):
    store = tmp_path / ".sldb"
    store.mkdir()
    (store / "store_index.yaml").write_text("stores: []\nmodels: []\nhash_a: ''\n")
    nested = tmp_path / "src" / "models"
    nested.mkdir(parents=True)
    assert find_local_store(nested) == store


def test_find_local_store_with_core_layout(tmp_path):
    store = tmp_path / ".sldb"
    store.mkdir()
    store_index_path(store).parent.mkdir(parents=True, exist_ok=True)
    store_index_path(store).write_text("stores: []\nmodels: []\nhash_a: ''\n")
    assert find_local_store(tmp_path) == store


def test_find_local_store_returns_none_when_missing(tmp_path):
    assert find_local_store(tmp_path) is None


def test_project_store_skips_home_global_store(tmp_path, monkeypatch):
    home = tmp_path / "home"
    project = home / "project"
    project.mkdir(parents=True)
    global_store = home / ".sldb"
    global_store.mkdir()
    (global_store / "store_index.yaml").write_text("stores: []\nmodels: []\nhash_a: ''\n")
    monkeypatch.setenv("HOME", str(home))
    assert find_project_store(project) is None
    assert ancestor_stores(project) == [global_store]


def test_project_store_prefers_nested_store_over_ancestor(tmp_path):
    parent = tmp_path / "parent"
    nested = parent / "child"
    nested.mkdir(parents=True)
    for root in (parent, nested):
        store = root / ".sldb"
        store.mkdir()
        (store / "store_index.yaml").write_text("stores: []\nmodels: []\nhash_a: ''\n")
    assert find_project_store(nested / "src") == nested / ".sldb"


def _git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


def _repo_with_worktree(tmp_path, *, main_store=True, worktree_store=False):
    """A repo that ignores `.sldb`, a superior folder with an unrelated store, and a linked worktree."""
    if shutil.which("git") is None:
        pytest.skip("git is not available")
    superior = tmp_path / ".sldb"
    superior.mkdir(parents=True)
    (superior / "store_index.yaml").write_text("stores: []\nmodels: []\nhash_a: ''\n")
    main = tmp_path / "main"
    main.mkdir()
    _git("init", "-q", cwd=main)
    _git("config", "user.email", "test@example.invalid", cwd=main)
    _git("config", "user.name", "Test", cwd=main)
    (main / ".gitignore").write_text(".sldb/\n.sldb_cache/\n")
    (main / "tracked.txt").write_text("hola\n")
    _git("add", ".", cwd=main)
    _git("commit", "-qm", "init", cwd=main)
    if main_store:
        store = main / ".sldb"
        store.mkdir()
        (store / "store.yaml").write_text("stores: []\nmodels: []\n")
    worktree = tmp_path / "wt"
    _git("worktree", "add", "-q", str(worktree), cwd=main)
    assert not (worktree / ".sldb").exists()
    if worktree_store:
        store = worktree / ".sldb"
        store.mkdir()
        (store / "store.yaml").write_text("stores: []\nmodels: []\n")
    return main, worktree


def test_worktree_resolves_main_checkout_store_not_superior(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    main, worktree = _repo_with_worktree(tmp_path)
    nested = worktree / "src"
    nested.mkdir()
    assert find_project_store(worktree) == main / ".sldb"
    assert find_project_store(nested) == main / ".sldb"
    assert find_local_store(worktree) == main / ".sldb"
    assert ancestor_stores(worktree) == [main / ".sldb"]


def test_worktree_with_own_store_prefers_it_over_main_checkout(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    main, worktree = _repo_with_worktree(tmp_path, worktree_store=True)
    assert find_project_store(worktree) == worktree / ".sldb"
    assert ancestor_stores(worktree) == [worktree / ".sldb", main / ".sldb"]


def test_worktree_without_any_repo_store_never_takes_superior_store(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    main, worktree = _repo_with_worktree(tmp_path, main_store=False)
    assert find_project_store(worktree) is None
    assert find_local_store(worktree) is None
    assert ancestor_stores(worktree) == []
    assert find_project_store(main) is None


def test_open_store_from_worktree_uses_main_checkout_store(tmp_path, monkeypatch):
    from sldb.api.stores.open_store import open_store
    from sldb.api.stores.store_context import get_store_context

    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    main, worktree = _repo_with_worktree(tmp_path)
    monkeypatch.chdir(worktree)
    location = open_store()
    assert location.store_path == main / ".sldb"
    assert location.project_root == main
    # The CLI asks for the same pair through get_store_context.
    assert get_store_context(None) == (main / ".sldb", main)


def test_cli_without_store_from_worktree_uses_main_checkout_store(tmp_path, monkeypatch, capsys):
    from sldb.cli import main as cli_main

    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    main, worktree = _repo_with_worktree(tmp_path)
    monkeypatch.chdir(worktree)
    assert cli_main(["models", "list"]) == 0
    assert str(main / ".sldb") in capsys.readouterr().out
