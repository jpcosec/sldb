"""H2 and H3 of inbox 3895e9f7: with two documents their model rejects, untracking one of the
model's documents and a transactional write of a valid one succeed and touch nothing else; a
transaction that fails leaves the tree as it was. Each write runs in a fresh process, as a CLI
does, with the caches kept (warm) or gone as in a clean clone (cold): only a cold cache rebuilds
every document's edges, which is where an invalid neighbour used to stop the write (H2) and
leave its shards rewritten (H3).

The index is rows of `.sldb/core/index.sqlite` (and `documents_dirty.json` beside the cache
marks what to re-check): those files move on every write, so the file snapshots leave them out
and the rows are compared through `index_documents.contents`."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from sldb.store.io import index_db
from sldb.store.io.index_documents import contents

from tests.store.invalid_memo_store import store_with_invalid  # noqa: F401 - the fixture

_SRC = Path(__file__).resolve().parents[2] / "src"
_TX = "with api.transaction(sp, py) as tx:\n    api.replace_text(sp, 'c', '# c', '# c2', transaction=tx, pythonpath=py)\n"


def _tree(root: Path, cache: bool = False) -> dict[str, bytes]:
    """Every file under the project, lock files and the index database aside; the regenerable
    cache only with `cache`."""
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*"))
            if p.is_file() and "locks" not in p.parts and (cache or ".sldb_cache" not in p.parts) and not _bookkeeping(p)}


def _bookkeeping(path: Path) -> bool:
    return path.name.startswith(index_db.DB_NAME) or path.name == "documents_dirty.json"


def _rows_of(sp: Path, *names: str) -> dict:
    """Every index row that belongs to one of these documents (its entry, sections, semantic, edges)."""
    return {key: value for key, value in contents(sp).items() if key[-1] in names}


def _changed(before: dict[str, bytes], after: dict[str, bytes]) -> set[str]:
    return {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}


def _run(store, cache: str, code: str) -> subprocess.CompletedProcess:
    """`code` in a new process over the store (`api`, `sp`, `py` bound); `cold` drops every cache first."""
    root, sp, py = store
    if cache == "cold":
        shutil.rmtree(root / ".sldb_cache", ignore_errors=True)
        shutil.rmtree(os.environ["XDG_CACHE_HOME"], ignore_errors=True)
    prelude = f"import sys\nsys.path[:0] = [{str(_SRC)!r}, {py!r}]\nfrom sldb import api\nsp, py = {str(sp)!r}, {py!r}\n"
    return subprocess.run([sys.executable, "-c", prelude + code], capture_output=True, text=True, cwd=root, timeout=300)


@pytest.mark.parametrize("cache", ["warm", "cold"])
@pytest.mark.parametrize("name", ["a", "c"])
def test_untracking_beside_invalid_documents_touches_only_that_one(store_with_invalid, cache, name):
    root, sp, _py = store_with_invalid
    others = tuple({"a", "b", "c"} - {name})
    before, rows_before = _tree(root), _rows_of(sp, *others)
    assert ("documents", sp.name, "Memo", name) in contents(sp) and rows_before
    done = _run(store_with_invalid, cache, f"api.untrack_document(sp, {name!r}, py)")
    assert done.returncode == 0, done.stderr
    changed = _changed(before, _tree(root))
    assert ("documents", sp.name, "Memo", name) not in contents(sp)
    assert not {"a.md", "b.md", "c.md"} & changed
    assert _rows_of(sp, *others) == rows_before


@pytest.mark.parametrize("cache", ["warm", "cold"])
def test_a_transactional_write_of_a_valid_document_touches_only_it(store_with_invalid, cache):
    root, sp, _py = store_with_invalid
    before, rows_before = _tree(root), _rows_of(sp, "a", "b")
    assert rows_before
    done = _run(store_with_invalid, cache, _TX)
    assert done.returncode == 0, done.stderr
    changed = _changed(before, _tree(root))
    assert "c.md" in changed
    assert not {"a.md", "b.md"} & changed
    assert _rows_of(sp, "a", "b") == rows_before


@pytest.mark.parametrize("cache", ["warm", "cold"])
def test_a_failed_transaction_leaves_the_tree_as_it_was(store_with_invalid, cache):
    """Derived shards included: what the rebuilds wrote in the cache is put back or removed."""
    root, sp, _py = store_with_invalid
    if cache == "cold":
        _run(store_with_invalid, cache, "")  # drops the caches; the snapshot below is taken cold
    before, rows_before = _tree(root, cache=True), contents(sp)
    done = _run(store_with_invalid, "warm", _TX.replace("pythonpath=py)\n", "pythonpath=py)\n    raise RuntimeError('on purpose')\n"))
    assert done.returncode != 0 and "RuntimeError: on purpose" in done.stderr
    assert "RollbackError" not in done.stderr
    assert _changed(before, _tree(root, cache=True)) == set()
    assert contents(sp) == rows_before
