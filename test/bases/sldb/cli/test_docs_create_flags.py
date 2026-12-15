"""`sldb docs create --model M --<field> <value>` builds the document from per-field flags."""

from __future__ import annotations

import sys

import pytest

from sldb.api import describe_model_fields
from sldb.cli import main as cli_main


def _write_note_models(base) -> str:
    sys.modules.pop("docs_create_flag_models", None)
    module = base / "docs_create_flag_models.py"
    module.write_text(
        '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class NoteDoc(StructuredNLDoc):
    __semantics__ = {"type": ["documentation", "Readme"]}
    __template__ = """# ⸢rev•title⸥

Code: ⸢rev•code⸥
Status: ⸢rev•status⸥
Count: ⸢rev•count⸥
Pinned: ⸢rev•pinned⸥

## Tasks

- ⸢rev,list•tasks⸥

## Semantic Tags

- ⸢rev,list•semantic_tags⸥
""".strip()
    title: str = Field(description="Document title.")
    code: str = Field(pattern=r"[A-Z]{2,4}-\\d+", description="Document code.")
    status: str = Field(default="draft", pattern="draft|published", description="Workflow status.")
    count: int = Field(default=2, description="How many.")
    pinned: bool = Field(default=False, description="Whether it is pinned.")
    tasks: list[str] = Field(default_factory=list, description="Task items.")
    semantic_tags: list[str] = Field(description="Semantic tags.")
''',
        encoding="utf-8",
    )
    return str(module.parent)


def _store_with_model(tmp_path):
    pythonpath = _write_note_models(tmp_path)
    root = tmp_path / "repo"
    root.mkdir()
    store = root / ".sldb"
    assert cli_main(["stores", "init", "--path", str(root)]) == 0
    assert cli_main(["models", "add", "docs_create_flag_models:NoteDoc", "--store", str(store), "--pythonpath", pythonpath]) == 0
    return root, store, pythonpath


def test_describe_model_fields_carry_default_and_pattern(tmp_path):
    sys.path.insert(0, _write_note_models(tmp_path))
    description = {f.name: f for f in describe_model_fields(_note_model())}
    assert description["code"].pattern == r"[A-Z]{2,4}-\d+"
    assert description["code"].required is True
    assert description["code"].default is None
    assert description["status"].default == "draft"
    assert description["status"].pattern == "draft|published"
    assert description["status"].required is False
    assert description["count"].default == 2
    assert description["pinned"].default is False
    assert description["tasks"].default == []
    assert description["title"].pattern is None


def _note_model():
    import importlib

    return importlib.import_module("docs_create_flag_models").NoteDoc


def test_docs_create_by_field_flags_without_payload(tmp_path):
    root, store, pythonpath = _store_with_model(tmp_path)
    out = root / "note.md"
    assert cli_main([
        "docs", "create", "--model", "NoteDoc", "-o", str(out),
        "--title", "My note", "--code=AB-12", "--status", "published",
        "--count", "3", "--pinned",
        "--tasks", "first", "--tasks", "second",
        "--semantic-tags", "project.sldb.database",
        "--store", str(store), "--pythonpath", pythonpath,
    ]) == 0
    text = out.read_text(encoding="utf-8")
    assert "# My note" in text
    assert "Code: AB-12" in text
    assert "Status: published" in text
    assert "Count: 3" in text
    assert "Pinned: True" in text
    assert "- first" in text
    assert "- second" in text


def test_docs_create_flags_merge_over_an_inline_payload(tmp_path):
    root, store, pythonpath = _store_with_model(tmp_path)
    out = root / "merged.md"
    payload = (
        '{"title": "From payload", "code": "CD-34", "count": 9,'
        ' "semantic_tags": ["project.sldb.database"]}'
    )
    assert cli_main([
        "docs", "create", "--model", "NoteDoc", "-o", str(out), payload,
        "--title", "Flag wins", "--store", str(store), "--pythonpath", pythonpath,
    ]) == 0
    text = out.read_text(encoding="utf-8")
    assert "# Flag wins" in text
    assert "Code: CD-34" in text
    assert "Count: 9" in text
    assert "Status: draft" in text


def test_docs_create_help_lists_the_model_fields_with_defaults(tmp_path, capsys):
    _root, store, pythonpath = _store_with_model(tmp_path)
    assert cli_main([
        "docs", "create", "--model", "NoteDoc",
        "--store", str(store), "--pythonpath", pythonpath, "--help",
    ]) == 0
    out = capsys.readouterr().out
    assert "--code" in out
    assert r"[A-Z]{2,4}-\d+" in out
    assert "--status" in out
    assert "draft" in out
    assert "--count" in out
    assert "2" in out


def test_docs_create_unknown_field_flag_is_an_error(tmp_path):
    root, store, pythonpath = _store_with_model(tmp_path)
    with pytest.raises(SystemExit):
        cli_main([
            "docs", "create", "--model", "NoteDoc", "-o", str(root / "nope.md"),
            "--title", "T", "--code", "AB-12", "--no_such_field", "x",
            "--semantic_tags", "project.sldb.database",
            "--store", str(store), "--pythonpath", pythonpath,
        ])
    assert not (root / "nope.md").exists()
