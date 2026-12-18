"""A PythonSymbolDoc whose symbol disappears is marked lost (kept, still tracked), alerted by
`stores check`, and unmarked when the symbol returns — through python-sync and through `stores build`."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from sldb.api import add_model, init_store, track_document_file
from sldb.stores.declare_store import declare_store
from sldb.stores.store_declaration import load_declaration, save_declaration
from sldb.cli import main

REPO = Path(__file__).resolve().parents[4]
KEPT_AND_GONE = 'def kept():\n    """Kept."""\n\n\ndef gone():\n    """Gone."""\n'
KEPT_ONLY = 'def kept():\n    """Kept."""\n'


def _project(tmp_path):
    (tmp_path / "src" / "demo").mkdir(parents=True)
    (tmp_path / "src" / "demo" / "m.py").write_text(KEPT_AND_GONE, encoding="utf-8")
    sp = init_store(tmp_path).store_path
    add_model(sp, "sldb.models.relation_type_doc:RelationTypeDoc")
    (tmp_path / "types").mkdir()
    for name in ("contains", "imports", "references"):
        shutil.copy(REPO / "sldb" / "relation_types" / f"{name}.md", tmp_path / "types" / f"{name}.md")
        track_document_file(sp, "RelationTypeDoc", tmp_path / "types" / f"{name}.md", name)
    return sp


def _sync(tmp_path, capsys):
    capsys.readouterr()
    assert main(["selfdoc", "python-sync", "--source-root", "src", "--system", "demo"]) == 0
    return json.loads(capsys.readouterr().out)


def _gone_doc(tmp_path):
    return next((tmp_path / "knowledge" / "symbols").glob("*gone*.md"))


def _stores_check_alerts(tmp_path, capsys):
    capsys.readouterr()
    assert main(["stores", "check", "--format", "json"]) == 0
    return json.loads(capsys.readouterr().out)


def test_a_disappeared_symbol_is_marked_lost_alerted_and_unmarked_on_return(tmp_path, monkeypatch, capsys):
    sp = _project(tmp_path)
    monkeypatch.chdir(tmp_path)
    report = _sync(tmp_path, capsys)
    doc = _gone_doc(tmp_path)
    assert "lost: false" in doc.read_text(encoding="utf-8") and report["lost"] == []

    (tmp_path / "src" / "demo" / "m.py").write_text(KEPT_ONLY, encoding="utf-8")
    report = _sync(tmp_path, capsys)
    assert doc.exists(), "the document is kept, not deleted"
    assert "lost: true" in doc.read_text(encoding="utf-8")
    assert report["lost"] == [str(doc.relative_to(tmp_path))]
    assert "selfdoc/symbol-lost" in [a["code"] for a in report["alerts"]]
    checked = _stores_check_alerts(tmp_path, capsys)
    assert [a["code"] for a in checked["alerts"]] == ["store/symbol-lost"]
    assert checked["alerts"][0]["subject"].endswith(f":{doc.stem}")
    # still tracked: it is among the checked models' documents
    assert doc.stem in [d["name"] for m in checked["models"] for d in m["documents"]]

    # and `stores build` (through its declared python-sync generator) unmarks it when it returns
    declaration = declare_store(sp, tmp_path)
    declaration.generate = [{"command": "selfdoc python-sync", "args": ["--source-root", "src", "--system", "demo"]}]
    save_declaration(sp, declaration)
    (tmp_path / "src" / "demo" / "m.py").write_text(KEPT_AND_GONE, encoding="utf-8")
    capsys.readouterr()
    assert main(["stores", "build", "--store", str(sp)]) == 0
    capsys.readouterr()
    assert "lost: false" in doc.read_text(encoding="utf-8")
    assert "store/symbol-lost" not in [a["code"] for a in _stores_check_alerts(tmp_path, capsys)["alerts"]]

    # deleting it again, `stores build` marks it lost (not only python-sync)
    (tmp_path / "src" / "demo" / "m.py").write_text(KEPT_ONLY, encoding="utf-8")
    assert main(["stores", "build", "--store", str(sp)]) == 0
    capsys.readouterr()
    assert "lost: true" in doc.read_text(encoding="utf-8")
    assert "store/symbol-lost" in [a["code"] for a in _stores_check_alerts(tmp_path, capsys)["alerts"]]


def _sync_with(tmp_path, capsys, *extra, system="demo"):
    capsys.readouterr()
    assert main(["selfdoc", "python-sync", "--source-root", "src", "--system", system, *extra]) == 0
    return json.loads(capsys.readouterr().out)


def test_prune_lost_deletes_only_the_lost_documents_of_the_system(tmp_path, monkeypatch, capsys):
    _project(tmp_path)
    monkeypatch.chdir(tmp_path)
    _sync_with(tmp_path, capsys)
    _sync_with(tmp_path, capsys, system="other")
    doc = next((tmp_path / "knowledge" / "symbols").glob("python-demo-*gone*.md"))
    other = next((tmp_path / "knowledge" / "symbols").glob("python-other-*gone*.md"))
    (tmp_path / "src" / "demo" / "m.py").write_text(KEPT_ONLY, encoding="utf-8")
    assert _sync_with(tmp_path, capsys)["pruned"] == [] and doc.exists()  # without the flag: only marked lost
    report = _sync_with(tmp_path, capsys, "--prune-lost")
    assert report["pruned"] == [doc.stem] and not doc.exists()
    assert other.exists(), "a document of another system is left alone"
    checked = _stores_check_alerts(tmp_path, capsys)
    assert doc.stem not in [d["name"] for m in checked["models"] for d in m["documents"]]
    assert _sync_with(tmp_path, capsys, "--prune-lost")["pruned"] == []


def test_prune_lost_also_drops_tracked_symbols_whose_file_and_symbol_are_gone(tmp_path, monkeypatch, capsys):
    """An interrupted prune deleted the files and rolled the index back: those documents had no
    file to read as lost, so `--prune-lost` never saw them and `stores check` kept reporting them."""
    _project(tmp_path)
    monkeypatch.chdir(tmp_path)
    _sync_with(tmp_path, capsys)
    _sync_with(tmp_path, capsys, system="other")
    doc = next((tmp_path / "knowledge" / "symbols").glob("python-demo-*gone*.md"))
    other = next((tmp_path / "knowledge" / "symbols").glob("python-other-*gone*.md"))
    (tmp_path / "src" / "demo" / "m.py").write_text(KEPT_ONLY, encoding="utf-8")
    doc.unlink()
    other.unlink()
    from sldb.store import documents_hash

    assert doc.stem in _sync_with(tmp_path, capsys, "--prune-lost")["pruned"]
    names = [e.name for e in documents_hash.entries_of(tmp_path / ".sldb", "PythonSymbolDoc")]
    assert doc.stem not in names and other.stem in names, "another system's documents are left alone"
