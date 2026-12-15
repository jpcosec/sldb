from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

from sldb.cli import main as cli_main
from sldb.store.io import load_documents_index, load_models_index, load_store_index


def _write_models(base: Path) -> str:
    sys.modules.pop("cli_v2_models", None)
    module = base / "cli_v2_models.py"
    module.write_text(
        '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class RoadmapDoc(StructuredNLDoc):
    __semantics__ = {"type": ["documentation", "Readme"]}
    __template__ = """# ⸢rev•title⸥

Status: ⸢rev•status⸥

## Tasks

- ⸢rev,list•tasks⸥

## Semantic Tags

- ⸢rev,list•semantic_tags⸥
""".strip()
    title: str = Field(description="Document title.")
    status: str = Field(description="Workflow status.")
    tasks: list[str] = Field(description="Task items.")
    semantic_tags: list[str] = Field(description="Semantic tags.")
''',
        encoding="utf-8",
    )
    return str(module.parent)


def _write_federated_models(base: Path) -> str:
    sys.modules.pop("federated_models", None)
    module = base / "federated_models.py"
    module.write_text(
        '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class RequestDoc(StructuredNLDoc):
    __template__ = """# ⸢rev•title⸥

⸢rev,markdown•body⸥
""".strip()
    title: str = Field(description="Request title.")
    body: str = Field(description="Request body.")
''',
        encoding="utf-8",
    )
    return str(module.parent)


def _setup_store(tmp_path: Path) -> tuple[Path, str]:
    pythonpath = _write_models(tmp_path)
    root = tmp_path / "repo"
    root.mkdir()
    store = root / ".sldb"
    assert cli_main(["stores", "init", "--path", str(root)]) == 0
    assert (
        cli_main(
            [
                "models",
                "add",
                "cli_v2_models:RoadmapDoc",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    assert (
        cli_main(
            [
                "docs",
                "create",
                "--model",
                "RoadmapDoc",
                "-o",
                str(root / "roadmap.md"),
                json.dumps(
                    {
                        "title": "Roadmap",
                        "status": "draft",
                        "tasks": ["Ship CLI", "Write docs"],
                        "semantic_tags": ["project.sldb.database"],
                    }
                ),
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    return store, pythonpath


def _write_template(path: Path, content: str) -> Path:
    path.write_text(content, encoding="utf-8")
    return path


def _model_index_path(store: Path, model_name: str) -> Path:
    entry = next(m for m in load_store_index(store).models if m.name == model_name)
    return store.parent / entry.models_index


def test_docs_create_accepts_long_inline_json_payload(tmp_path):
    pythonpath = _write_models(tmp_path)
    root = tmp_path / "repo"
    root.mkdir()
    store = root / ".sldb"
    assert cli_main(["stores", "init", "--path", str(root)]) == 0
    assert (
        cli_main(
            [
                "models",
                "add",
                "cli_v2_models:RoadmapDoc",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )

    long_title = "x" * 300
    output = root / "long-inline.md"
    assert (
        cli_main(
            [
                "docs",
                "create",
                "--model",
                "RoadmapDoc",
                "-o",
                str(output),
                json.dumps(
                    {
                        "title": long_title,
                        "status": "draft",
                        "tasks": ["Ship CLI"],
                        "semantic_tags": ["project.sldb.database"],
                    }
                ),
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )

    assert output.exists()
    assert f"# {long_title}" in output.read_text(encoding="utf-8")


def test_docs_create_accepts_linked_store_alias(tmp_path, monkeypatch):
    pythonpath = _write_federated_models(tmp_path)
    central = tmp_path / "central"
    target = tmp_path / "target"
    central.mkdir()
    target.mkdir()
    central_store = central / ".sldb"
    target_store = target / ".sldb"

    assert cli_main(["stores", "init", "--path", str(central)]) == 0
    assert cli_main(["stores", "init", "--path", str(target)]) == 0
    monkeypatch.chdir(central)
    assert (
        cli_main(
            [
                "models",
                "add",
                "federated_models:RequestDoc",
                "--store",
                str(target_store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    assert (
        cli_main(
            [
                "stores",
                "add",
                str(target_store),
                "--name",
                "target",
                "--store",
                str(central_store),
            ]
        )
        == 0
    )

    assert (
        cli_main(
            [
                "docs",
                "create",
                "--store",
                "target",
                "--model",
                "RequestDoc",
                "-o",
                str(target / "desk/inbox/request-123.md"),
                json.dumps({"title": "Need review", "body": "Please review this."}),
                "--pythonpath",
                pythonpath,
            ],
        )
        == 0
    )

    output = target / "desk" / "inbox" / "request-123.md"
    assert output.exists()
    assert "# Need review" in output.read_text(encoding="utf-8")
    docs_index = load_documents_index(
        target / ".sldb" / "core" / "documents" / "RequestDoc.yaml"
    )
    assert [doc.path for doc in docs_index.documents] == [
        "desk/inbox/request-123.md"
    ]


def test_docs_create_uses_model_from_linked_store_namespace(tmp_path, monkeypatch):
    pythonpath = _write_federated_models(tmp_path)
    central = tmp_path / "central"
    models_repo = tmp_path / "deskops"
    target = tmp_path / "target"
    central.mkdir()
    models_repo.mkdir()
    target.mkdir()
    central_store = central / ".sldb"
    models_store = models_repo / ".sldb"
    target_store = target / ".sldb"

    assert cli_main(["stores", "init", "--path", str(central)]) == 0
    assert cli_main(["stores", "init", "--path", str(models_repo)]) == 0
    assert cli_main(["stores", "init", "--path", str(target)]) == 0
    monkeypatch.chdir(central)
    assert (
        cli_main(
            [
                "models",
                "add",
                "federated_models:RequestDoc",
                "--store",
                str(models_store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    assert (
        cli_main(
            [
                "stores",
                "add",
                str(models_store),
                "--name",
                "deskops",
                "--store",
                str(central_store),
            ]
        )
        == 0
    )
    assert (
        cli_main(
            [
                "stores",
                "add",
                str(target_store),
                "--name",
                "target",
                "--store",
                str(central_store),
            ]
        )
        == 0
    )

    assert (
        cli_main(
            [
                "docs",
                "create",
                "--store",
                "target",
                "--model",
                "deskops:RequestDoc",
                "-o",
                str(target / "desk/inbox/request-456.md"),
                json.dumps({"title": "Need model", "body": "Use deskops model."}),
                "--pythonpath",
                pythonpath,
            ],
        )
        == 0
    )

    output = target / "desk" / "inbox" / "request-456.md"
    assert output.exists()
    assert "Use deskops model." in output.read_text(encoding="utf-8")
    docs_index = load_documents_index(
        target / ".sldb" / "core" / "documents" / "RequestDoc.yaml"
    )
    assert [doc.path for doc in docs_index.documents] == [
        "desk/inbox/request-456.md"
    ]


def test_help_topics(capsys):
    assert cli_main(["--help"]) == 0
    out = capsys.readouterr().out
    assert "SLDB's main workflow is:" in out
    assert "Primary surfaces:" in out
    assert "raw-find" not in out
    assert "extract, render, validate   Direct model-first operations without a store" in out

    original_argv = sys.argv[:]
    try:
        sys.argv = ["sldb", "--help"]
        assert cli_main() == 0
        out = capsys.readouterr().out
        assert "SLDB's main workflow is:" in out
        assert "raw-find" not in out
    finally:
        sys.argv = original_argv

    assert cli_main(["help"]) == 0
    out = capsys.readouterr().out
    assert "not `bash sldb ...`" in out
    assert "explore   Deep markdown docs and docstring search" in out
    assert "faq       Question-oriented onboarding answers" in out

    assert cli_main(["help", "fields"]) == 0
    out = capsys.readouterr().out
    assert "fields append" in out
    assert "CRUD" in out
    capsys.readouterr()
    assert cli_main(["help", "sections"]) == 0
    out = capsys.readouterr().out
    assert "sections show" in out
    assert "sections find" in out
    assert "sections fields" in out
    capsys.readouterr()
    assert cli_main(["help", "explore"]) == 0
    out = capsys.readouterr().out
    assert "Deep search over markdown docs and Python docstrings" in out
    assert "--source all|docs|docstrings" in out

    assert cli_main(["find", "--help"]) == 0
    out = capsys.readouterr().out
    assert "Use `physical` for names, paths, section titles, and" in out.replace("\n", " ")
    assert "sldb find roadmap --in physical --type doc" in out
    assert "Typical shapes:" in out

    assert cli_main(["docs", "--help"]) == 0
    out = capsys.readouterr().out
    assert "`recover` and `compose` work on explicit Markdown links and" in out.replace("\n", " ")
    assert "Resolve [[links]] and report their targets." in out
    assert "Expand ![[transclusions]] into composed Markdown." in out

    assert cli_main(["docs", "recover", "--help"]) == 0
    out = capsys.readouterr().out
    assert "sldb docs recover roadmap --store .sldb" in out

    assert cli_main(["docs", "compose", "--help"]) == 0
    out = capsys.readouterr().out
    assert "Output path or - for stdout" in out

    assert cli_main(["models", "--help"]) == 0
    out = capsys.readouterr().out
    assert "list                List registered models." in out

    assert cli_main(["help", "models"]) == 0
    out = capsys.readouterr().out
    assert "models list --store .sldb" in out


def test_faq_lists_and_selects_questions(capsys):
    # The repo's FAQ by path: finding it through the repo's store needs that (derived) store built.
    faq = ["--faq-path", str(Path(__file__).resolve().parents[4] / "docs" / "faq.md")]
    assert cli_main(["faq", *faq]) == 0
    out = capsys.readouterr().out
    assert "SLDB FAQ questions:" in out
    assert "What exactly is a store?" in out

    assert cli_main(["faq", "store", *faq]) == 0
    out = capsys.readouterr().out
    assert "What exactly is a store?" in out
    assert "A store is SLDB's metadata workspace" in out



def test_models_list_lists_registered_models(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    capsys.readouterr()

    assert (
        cli_main(["models", "list", "--store", str(store)])
        == 0
    )
    out = capsys.readouterr().out
    assert "Models in" in out
    assert "RoadmapDoc | cli_v2_models:RoadmapDoc" in out
    assert "1 docs" in out

    assert (
        cli_main(["models", "list", "--store", str(store), "--format", "json"])
        == 0
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["models"][0]["name"] == "RoadmapDoc"
    assert payload["models"][0]["documents"] == 1


def test_models_list_fails_on_no_store_and_no_global(tmp_path, capsys, monkeypatch):
    project = tmp_path / "no-store-project"
    project.mkdir()
    monkeypatch.chdir(project)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))

    with pytest.raises(SystemExit) as exc:
        cli_main(["models", "list"])
    assert "No local .sldb store found" in str(exc.value)
    assert "No global store exists" in str(exc.value)
    assert "sldb stores init --path ." in str(exc.value)


def test_models_list_falls_back_to_global_when_no_local(tmp_path, capsys, monkeypatch):
    project = tmp_path / "no-store-project"
    project.mkdir()
    monkeypatch.chdir(project)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))

    home_store_root = Path.home()
    (home_store_root / ".sldb" / "core").mkdir(parents=True, exist_ok=True)
    (home_store_root / ".sldb" / "runtime").mkdir(parents=True, exist_ok=True)
    from sldb.store.io import save_store_index
    from sldb.store.models import StoreIndex

    save_store_index(home_store_root / ".sldb", StoreIndex())

    result = cli_main(["models", "list"])
    assert result == 0
    stderr = capsys.readouterr().err
    assert "falling back to global store" in stderr




def test_explore_searches_docs_and_docstrings(tmp_path, capsys):
    docs_root = tmp_path / "docs"
    code_root = tmp_path / "src"
    docs_root.mkdir()
    code_root.mkdir()

    (docs_root / "faq.md").write_text(
        "# FAQ\n\nThe store keeps metadata close to Markdown.\n",
        encoding="utf-8",
    )
    (code_root / "knowledge.py").write_text(
        '"""Store helpers for SLDB docs."""\n\n\nclass Guide:\n    """StructuredNLDoc-oriented guide surface."""\n',
        encoding="utf-8",
    )

    assert (
        cli_main(
            [
                "explore",
                "store",
                "--docs-root",
                str(docs_root),
                "--code-root",
                str(code_root),
                "--format",
                "json",
            ]
        )
        == 0
    )
    payload = json.loads(capsys.readouterr().out)["results"]
    assert any(item["source"] == "docs" for item in payload)
    assert any(item["source"] == "docstrings" for item in payload)

    assert (
        cli_main(
            [
                "docs",
                "explore",
                "StructuredNLDoc",
                "--source",
                "docstrings",
                "--docs-root",
                str(docs_root),
                "--code-root",
                str(code_root),
                "--format",
                "json",
            ]
        )
        == 0
    )
    payload = json.loads(capsys.readouterr().out)["results"]
    assert payload[0]["source"] == "docstrings"
    assert payload[0]["anchor"] == "Guide"


def test_ast_show_document_has_sections(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    capsys.readouterr()
    assert (
        cli_main(
            [
                "ast",
                "show",
                "docs/roadmap",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    payload = json.loads(capsys.readouterr().out)
    assert payload["document"]["name"] == "roadmap"
    titles = [section["title"] for section in payload["document"]["sections"]]
    assert "Tasks" in titles
    assert payload["document"]["ir"]["context"]["physical"]["path"] == "roadmap.md"
    assert payload["document"]["ir"]["structure"][0]["kind"] == "section"
    assert payload["document"]["ir"]["graph"]["edges"][0]["relation"] == "has_section"
    assert payload["document"]["ir"]["context_index"][0]["title"] == "Roadmap"
    assert (
        "type.documentation.Readme"
        in payload["document"]["ir"]["context_index"][1]["about"]
    )


def test_ast_show_field_nodes_have_owning_section(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    capsys.readouterr()
    assert (
        cli_main(
            [
                "ast",
                "show",
                "docs/roadmap",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    payload = json.loads(capsys.readouterr().out)
    nodes = payload["document"]["ir"]["nodes"]
    field_to_section = {node["field_path"]: node["owning_section"] for node in nodes}
    assert field_to_section["title"] == "roadmap"
    assert field_to_section["status"] == "roadmap"
    assert field_to_section["tasks"] == "roadmap/tasks"
    assert field_to_section["semantic_tags"] == "roadmap/semantic-tags"


def test_find_supports_physical_and_semantic(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    capsys.readouterr()
    assert (
        cli_main(
            [
                "find",
                "roadmap",
                "--in",
                "physical",
                "--type",
                "doc",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    physical = json.loads(capsys.readouterr().out)["results"]
    assert physical[0]["doc"] == "roadmap"

    assert (
        cli_main(
            [
                "find",
                "type.documentation.Readme",
                "--in",
                "semantic",
                "--type",
                "doc",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    semantic = json.loads(capsys.readouterr().out)["results"]
    # Semantic index exposes the full sorted tag set: model semantics (base
    # representation/source defaults plus the declared type) union payload tags.
    assert semantic[0]["semantic_tags"] == [
        "project.sldb.database",
        "representation.markdown",
        "source.document.markdown",
        "type.documentation.Readme",
    ]


def test_models_template_edit_writes_draft_without_mutating_active_source(tmp_path):
    store, pythonpath = _setup_store(tmp_path)
    module_path = Path(pythonpath) / "cli_v2_models.py"
    original = module_path.read_text(encoding="utf-8")
    template_path = _write_template(
        tmp_path / "updated.template.md",
        "# ⸢rev•title⸥\n\nSummary: active draft\n\nStatus: ⸢rev•status⸥\n\n## Tasks\n\n- ⸢rev,list•tasks⸥\n\n## Semantic Tags\n\n- ⸢rev,list•semantic_tags⸥\n",
    )

    assert (
        cli_main(
            [
                "models",
                "template",
                "edit",
                "RoadmapDoc",
                "--input",
                str(template_path),
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )

    draft_path = module_path.with_name(module_path.name + ".temp")
    assert draft_path.exists()
    assert "Summary: active draft" in draft_path.read_text(encoding="utf-8")
    assert module_path.read_text(encoding="utf-8") == original


def test_models_validate_promotes_valid_template_draft_and_reindexes(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    module_path = Path(pythonpath) / "cli_v2_models.py"
    template_path = _write_template(
        tmp_path / "promote.template.md",
        "# ⸢rev•title⸥\n\nStatus: ⸢rev•status⸥\n\n## Tasks\n\n- ⸢rev,list•tasks⸥\n\n## Semantic Tags\n\n- ⸢rev,list•semantic_tags⸥\n\n## Review\n\nReady for validation.\n",
    )
    assert (
        cli_main(
            [
                "models",
                "template",
                "edit",
                "RoadmapDoc",
                "--input",
                str(template_path),
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )

    capsys.readouterr()
    assert (
        cli_main(
            [
                "models",
                "validate",
                "RoadmapDoc",
                "--promote",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    assert "validated draft" in capsys.readouterr().out
    assert "## Review" in module_path.read_text(encoding="utf-8")
    assert not module_path.with_name(module_path.name + ".temp").exists()

    capsys.readouterr()
    assert (
        cli_main(["stores", "check", "--store", str(store), "--pythonpath", pythonpath])
        == 0
    )


def test_models_validate_rejects_draft_with_unknown_field_reference(tmp_path):
    store, pythonpath = _setup_store(tmp_path)
    template_path = _write_template(
        tmp_path / "invalid.template.md",
        "# ⸢rev•title⸥\n\nMissing: ⸢rev•missing_field⸥\n",
    )
    assert (
        cli_main(
            [
                "models",
                "template",
                "edit",
                "RoadmapDoc",
                "--input",
                str(template_path),
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )

    with pytest.raises(SystemExit, match="references unknown fields: missing_field"):
        cli_main(
            [
                "models",
                "validate",
                "RoadmapDoc",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )


def test_models_validate_loads_model_with_relative_imports_in_subpackage(tmp_path, capsys):
    # Registered through the subpackage that re-exports it, while the class is defined
    # in a submodule of that subpackage and imports a sibling relatively: loading it
    # from its source file must resolve `.base` inside the subpackage, not its parent.
    for name in [n for n in sys.modules if n == "cli_v2_validate_pkg" or n.startswith("cli_v2_validate_pkg.")]:
        sys.modules.pop(name)
    pythonpath = tmp_path / "src"
    package = pythonpath / "cli_v2_validate_pkg" / "models"
    package.mkdir(parents=True)
    (pythonpath / "cli_v2_validate_pkg" / "__init__.py").write_text("", encoding="utf-8")
    (package / "__init__.py").write_text("from .atom import AtomDoc\n", encoding="utf-8")
    (package / "base.py").write_text(
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n\n"
        "class BaseDoc(StructuredNLDoc):\n"
        '    __template__ = "# \u2e20rev\u2022title\u2e21"\n'
        '    title: str = Field(description="Title.")\n',
        encoding="utf-8",
    )
    (package / "atom.py").write_text(
        "from pydantic import Field\n"
        "from .base import BaseDoc\n\n\n"
        "class AtomDoc(BaseDoc):\n"
        '    __template__ = "# \u2e20rev\u2022title\u2e21\\n\\nBody: \u2e20rev\u2022body\u2e21\\n"\n'
        '    body: str = Field(description="Body.", default="")\n',
        encoding="utf-8",
    )
    root = tmp_path / "repo"
    root.mkdir()
    store = root / ".sldb"
    assert cli_main(["stores", "init", "--path", str(root)]) == 0
    assert (
        cli_main(
            [
                "models",
                "add",
                "cli_v2_validate_pkg.models:AtomDoc",
                "--store",
                str(store),
                "--pythonpath",
                str(pythonpath),
            ]
        )
        == 0
    )
    capsys.readouterr()
    assert (
        cli_main(
            [
                "models",
                "validate",
                "AtomDoc",
                "--store",
                str(store),
                "--pythonpath",
                str(pythonpath),
                "--format",
                "json",
            ]
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out)["valid"] is True


def test_models_validate_resolves_deferred_annotations_with_submodel(tmp_path, capsys):
    # With `from __future__ import annotations` the annotations are strings and the draft
    # loader executes the file under an unregistered module name, so pydantic cannot find
    # `Literal` or the nested submodel unless validate rebuilds with the module namespace.
    sys.modules.pop("cli_v2_deferred_models", None)
    pythonpath = tmp_path / "src"
    pythonpath.mkdir()
    (pythonpath / "cli_v2_deferred_models.py").write_text(
        "from __future__ import annotations\n"
        "from typing import Literal\n"
        "from pydantic import BaseModel, Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n\n"
        "class Rule(BaseModel):\n"
        '    kind: Literal["must", "should"] = Field(description="Kind.")\n'
        '    text: str = Field(description="Text.")\n\n\n'
        "class DeferredDoc(StructuredNLDoc):\n"
        '    __template__ = "# \u2e22rev\u2022title\u2e25\\n\\nKind: \u2e22rev\u2022kind\u2e25\\n"\n'
        '    title: str = Field(description="Title.")\n'
        '    kind: Literal["must", "should"] = Field(description="Kind.")\n'
        '    rules: list[Rule] = Field(description="Rules.", default_factory=list)\n',
        encoding="utf-8",
    )
    root = tmp_path / "repo"
    root.mkdir()
    store = root / ".sldb"
    assert cli_main(["stores", "init", "--path", str(root)]) == 0
    assert cli_main(["models", "add", "cli_v2_deferred_models:DeferredDoc", "--store", str(store), "--pythonpath", str(pythonpath)]) == 0
    assert cli_main(["docs", "create", "--model", "DeferredDoc", "-o", str(root / "deferred.md"), json.dumps({"title": "Deferred", "kind": "must", "rules": [{"kind": "should", "text": "Check"}]}), "--store", str(store), "--pythonpath", str(pythonpath)]) == 0
    capsys.readouterr()
    assert cli_main(["models", "validate", "DeferredDoc", "--store", str(store), "--pythonpath", str(pythonpath), "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["valid"] is True


def test_models_fields_add_and_promote_bumps_model_version(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    module_path = Path(pythonpath) / "cli_v2_models.py"
    before = load_models_index(_model_index_path(store, "RoadmapDoc")).version

    assert (
        cli_main(
            [
                "models",
                "fields",
                "add",
                "RoadmapDoc",
                "summary",
                "--type",
                "str",
                "--description",
                "Short summary.",
                "--default",
                '"Pending review"',
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )

    template_path = _write_template(
        tmp_path / "field-add.template.md",
        "# ⸢rev•title⸥\n\nSummary: ⸢rev•summary⸥\n\nStatus: ⸢rev•status⸥\n\n## Tasks\n\n- ⸢rev,list•tasks⸥\n\n## Semantic Tags\n\n- ⸢rev,list•semantic_tags⸥\n",
    )
    assert (
        cli_main(
            [
                "models",
                "template",
                "edit",
                "RoadmapDoc",
                "--input",
                str(template_path),
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )

    capsys.readouterr()
    assert (
        cli_main(
            [
                "models",
                "validate",
                "RoadmapDoc",
                "--promote",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    after = load_models_index(_model_index_path(store, "RoadmapDoc")).version
    assert after == before + 1
    active_source = module_path.read_text(encoding="utf-8")
    assert (
        "summary: str = Field(default='Pending review', description='Short summary.')"
        in active_source
    )
    capsys.readouterr()
    assert (
        cli_main(
            [
                "models",
                "show",
                "RoadmapDoc",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    assert f"version: {after}" in capsys.readouterr().out


def test_models_fields_remove_requires_existing_field_and_bumps_version(
    tmp_path, capsys
):
    store, pythonpath = _setup_store(tmp_path)
    module_path = Path(pythonpath) / "cli_v2_models.py"

    with pytest.raises(SystemExit, match="Field 'missing' does not exist"):
        cli_main(
            [
                "models",
                "fields",
                "remove",
                "RoadmapDoc",
                "missing",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )

    before = load_models_index(_model_index_path(store, "RoadmapDoc")).version
    assert (
        cli_main(
            [
                "models",
                "fields",
                "remove",
                "RoadmapDoc",
                "semantic_tags",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    template_path = _write_template(
        tmp_path / "field-remove.template.md",
        "# ⸢rev•title⸥\n\nStatus: ⸢rev•status⸥\n\n## Tasks\n\n- ⸢rev,list•tasks⸥\n",
    )
    assert (
        cli_main(
            [
                "models",
                "template",
                "edit",
                "RoadmapDoc",
                "--input",
                str(template_path),
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )

    capsys.readouterr()
    assert (
        cli_main(
            [
                "models",
                "validate",
                "RoadmapDoc",
                "--promote",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    after = load_models_index(_model_index_path(store, "RoadmapDoc")).version
    assert after == before + 1
    active_source = module_path.read_text(encoding="utf-8")
    assert "semantic_tags:" not in active_source


def test_find_section_where_predicates(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    capsys.readouterr()

    assert (
        cli_main(
            [
                "find",
                "tasks",
                "--type",
                "section",
                "--where",
                '"Tasks" in about',
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    results = json.loads(capsys.readouterr().out)["results"]
    titles = [r["title"] for r in results]
    assert "Tasks" in titles

    assert (
        cli_main(
            [
                "find",
                "",
                "--type",
                "section",
                "--where",
                '"Semantic Tags" in about',
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    results = json.loads(capsys.readouterr().out)["results"]
    assert results[0]["title"] == "Semantic Tags"

    assert (
        cli_main(
            [
                "find",
                "",
                "--type",
                "section",
                "--where",
                '"Roadmap" in breadcrumbs',
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    results = json.loads(capsys.readouterr().out)["results"]
    assert len(results) > 1
    for r in results:
        assert "Roadmap" in r.get("breadcrumbs", [])

    assert (
        cli_main(
            [
                "find",
                "",
                "--type",
                "section",
                "--where",
                '"type.documentation.Readme" in semantic_tags',
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    results = json.loads(capsys.readouterr().out)["results"]
    assert len(results) == 3

    assert (
        cli_main(
            [
                "find",
                "",
                "--type",
                "section",
                "--where",
                'path = "roadmap.md#roadmap"',
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    results = json.loads(capsys.readouterr().out)["results"]
    assert results[0]["title"] == "Roadmap"

    assert (
        cli_main(
            [
                "find",
                "",
                "--type",
                "section",
                "--where",
                'path = "roadmap.md#roadmap/tasks"',
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    results = json.loads(capsys.readouterr().out)["results"]
    assert results[0]["title"] == "Tasks"


def test_fields_update_append_and_clean(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    capsys.readouterr()
    target = "docs/roadmap/tasks"
    assert (
        cli_main(
            [
                "fields",
                "append",
                target,
                '"Ship CLI"',
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    assert (
        cli_main(
            [
                "fields",
                "clean",
                target,
                "--dedupe",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    assert (
        cli_main(
            [
                "fields",
                "update",
                "docs/roadmap/status",
                '"accepted"',
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    capsys.readouterr()
    assert (
        cli_main(
            [
                "fields",
                "show",
                "docs/roadmap/status",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    status = json.loads(capsys.readouterr().out)
    assert status["value"] == "accepted"

    assert (
        cli_main(
            [
                "fields",
                "show",
                target,
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    tasks = json.loads(capsys.readouterr().out)["value"]
    assert tasks == ["Ship CLI", "Write docs"]


def test_fields_update_can_clear_list_field(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    capsys.readouterr()
    assert (
        cli_main(
            [
                "fields",
                "update",
                "docs/roadmap/tasks",
                "[]",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    capsys.readouterr()
    assert (
        cli_main(
            [
                "fields",
                "show",
                "docs/roadmap/tasks",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
            ]
        )
        == 0
    )
    value = json.loads(capsys.readouterr().out)
    assert value["value"] == []


def test_models_create_stdout(tmp_path, capsys):
    template = tmp_path / "template.md"
    template.write_text("# ⸢rev•title⸥\n", encoding="utf-8")
    fields = tmp_path / "fields.yaml"
    fields.write_text(
        """
fields:
  - name: title
    type: str
    description: Document title.
""".strip()
        + "\n",
        encoding="utf-8",
    )
    assert (
        cli_main(
            [
                "models",
                "create",
                "GeneratedDoc",
                "--template",
                str(template),
                "--fields",
                str(fields),
                "--stdout",
            ]
        )
        == 0
    )
    out = capsys.readouterr().out
    assert "class GeneratedDoc(StructuredNLDoc):" in out
    assert "title: str = Field(description=" in out
    assert "Document title." in out


def test_sections_show_command(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    capsys.readouterr()
    assert (
        cli_main(
            [
                "sections",
                "show",
                "roadmap",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    payload = json.loads(capsys.readouterr().out)
    titles = [entry["title"] for entry in payload["sections"]]
    assert "Roadmap" in titles
    assert "Tasks" in titles
    assert "Semantic Tags" in titles


def test_sections_find_command(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    capsys.readouterr()
    assert (
        cli_main(
            [
                "sections",
                "find",
                "tasks",
                "--in",
                "semantic",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    results = json.loads(capsys.readouterr().out)["results"]
    assert results[0]["title"] == "Tasks"

    assert (
        cli_main(
            [
                "sections",
                "find",
                "",
                "--where",
                '"Roadmap" in breadcrumbs',
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    results = json.loads(capsys.readouterr().out)["results"]
    assert len(results) >= 2


def test_sections_fields_command(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    capsys.readouterr()
    assert (
        cli_main(
            [
                "sections",
                "fields",
                "docs/roadmap/roadmap",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    fields = json.loads(capsys.readouterr().out)["fields"]
    field_paths = [f["field_path"] for f in fields]
    assert "title" in field_paths
    assert "status" in field_paths

    assert (
        cli_main(
            [
                "sections",
                "fields",
                "docs/roadmap/roadmap/tasks",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    fields = json.loads(capsys.readouterr().out)["fields"]
    field_paths = [f["field_path"] for f in fields]
    assert "tasks" in field_paths


def test_field_query_includes_owning_section(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    capsys.readouterr()
    assert (
        cli_main(
            [
                "fields",
                "query",
                "title",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    results = json.loads(capsys.readouterr().out)["results"]
    assert results[0]["owning_section"] == "roadmap"


def test_sections_show_identical_with_and_without_persisted_index(tmp_path, capsys):
    """Read-side commands produce identical section output with or without persisted index."""
    store, pythonpath = _setup_store(tmp_path)
    capsys.readouterr()

    assert (
        cli_main(
            [
                "sections",
                "show",
                "roadmap",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    before = json.loads(capsys.readouterr().out)

    assert (
        cli_main(
            ["stores", "update", "--store", str(store), "--pythonpath", pythonpath]
        )
        == 0
    )
    capsys.readouterr()

    assert (
        cli_main(
            [
                "sections",
                "show",
                "roadmap",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    after = json.loads(capsys.readouterr().out)

    before_sections = before.get("sections", [])
    after_sections = after.get("sections", [])
    assert len(before_sections) == len(after_sections)
    for b, a in zip(before_sections, after_sections):
        assert b["title"] == a["title"]
        assert b["path"] == a["path"]
        assert b["breadcrumbs"] == a["breadcrumbs"]
        assert b["about"] == a["about"]


def test_find_field_shows_owning_section(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    capsys.readouterr()
    assert (
        cli_main(
            [
                "find",
                "title",
                "--type",
                "field",
                "--store",
                str(store),
                "--pythonpath",
                pythonpath,
                "--format",
                "json",
            ]
        )
        == 0
    )
    results = json.loads(capsys.readouterr().out)["results"]
    assert results[0]["owning_section"] == "roadmap"


def _add_summary_draft(store: Path, pythonpath: str) -> None:
    assert (
        cli_main(
            [
                "models", "fields", "add", "RoadmapDoc", "summary",
                "--type", "str", "--description", "Short summary.", "--default", '"Pending review"',
                "--store", str(store), "--pythonpath", pythonpath,
            ]
        )
        == 0
    )


@pytest.mark.parametrize(
    "failing",
    [
        "resolve_model_ref",         # pre-write: model resolution
        "rehash_documents",          # pre-write: document hash pass
        "save_documents_index",      # mid-write: docs index written
        "save_models_index",         # mid-write: models index written
        "documents_hash.invalidate", # post-write: derived cache invalidation
        "rebuild_derived_indexes",   # post-write: derived index rebuild
        "cascade_store_hash",            # post-write: hash_a cascade
    ],
)
def test_models_promote_failure_restores_model_draft_and_indexes(tmp_path, monkeypatch, failing):
    """A promote whose reindex fails leaves the store as it was: active model, draft and indexes intact.

    Promote dispatches to the real ``models update`` route (``ModelCLI.update``), which calls
    `sldb.api.reindex_model`; the failure is injected on a module-level name of the API module that
    runs each stage. Each param is a distinct stage; all must land inside ``restored_on_failure``.
    """
    store, pythonpath = _setup_store(tmp_path)
    module_path = Path(pythonpath) / "cli_v2_models.py"
    draft_path = module_path.with_name(module_path.name + ".temp")
    _add_summary_draft(store, pythonpath)
    original, draft = module_path.read_text(encoding="utf-8"), draft_path.read_text(encoding="utf-8")
    before = load_models_index(_model_index_path(store, "RoadmapDoc")).version

    def boom(*args, **kwargs):
        raise RuntimeError("reindex failed")

    where = "sldb.stores.schema.model_registry.reindex_model" if failing == "rehash_documents" else "sldb.stores.schema.model_registry.model_index_writes"
    monkeypatch.setattr(f"{where}.{failing}", boom)
    with pytest.raises((SystemExit, RuntimeError)):
        cli_main(["models", "validate", "RoadmapDoc", "--promote", "--store", str(store), "--pythonpath", pythonpath])
    monkeypatch.undo()

    assert module_path.read_text(encoding="utf-8") == original
    assert draft_path.read_text(encoding="utf-8") == draft
    assert load_models_index(_model_index_path(store, "RoadmapDoc")).version == before
    assert cli_main(["stores", "check", "--store", str(store), "--pythonpath", pythonpath]) == 0


def test_models_promote_json_output_is_pure_json(tmp_path, capsys):
    """--format json keeps stdout parseable: update's progress line must not precede the report."""
    store, pythonpath = _setup_store(tmp_path)
    _add_summary_draft(store, pythonpath)
    capsys.readouterr()
    assert (
        cli_main(
            [
                "models", "validate", "RoadmapDoc", "--promote", "--format", "json",
                "--store", str(store), "--pythonpath", pythonpath,
            ]
        )
        == 0
    )
    report = json.loads(capsys.readouterr().out)
    assert report["promoted"] is True and report["draft"] is True


def test_version_prints_package_version_and_exits_zero(capsys):
    assert cli_main(["--version"]) == 0
    assert capsys.readouterr().out.startswith("sldb ")


def test_version_without_git_has_no_parenthesis(monkeypatch, capsys):
    import sldb.store.package_version as pv
    monkeypatch.setattr(pv, "source_revision", lambda: None)
    assert cli_main(["--version"]) == 0
    out = capsys.readouterr().out.strip()
    assert out == f"sldb {pv.package_version()}"
    assert "(" not in out


def test_version_with_git_shows_describe_in_parenthesis(monkeypatch, capsys):
    import sldb.store.package_version as pv
    monkeypatch.setattr(pv, "source_revision", lambda: "v0.1.13-1-gabc")
    assert cli_main(["--version"]) == 0
    out = capsys.readouterr().out
    assert out.startswith(f"sldb {pv.package_version()} ")
    assert "(v0.1.13-1-gabc at " in out


def test_docs_list_marks_what_docs_show_cannot_find(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    args = ["--store", str(store)]
    capsys.readouterr()
    assert cli_main(["docs", "list", "--format", "json", *args]) == 0
    assert "unresolvable" not in json.loads(capsys.readouterr().out)["documents"][0]
    (store.parent / "roadmap.md").unlink()  # still in the index: list names it, show cannot read it
    assert cli_main(["docs", "list", "--format", "json", *args]) == 0
    listed = json.loads(capsys.readouterr().out)["documents"]
    assert [(d["name"], d["unresolvable"]) for d in listed] == [(listed[0]["name"], "file-missing")]
    with pytest.raises(SystemExit, match="Unknown document target"):
        cli_main(["docs", "show", listed[0]["name"], *args, "--pythonpath", pythonpath])
    assert cli_main(["docs", "list", *args]) == 0
    assert "[unresolvable: file-missing]" in capsys.readouterr().out


def test_docs_list_marks_a_document_whose_model_does_not_import(tmp_path, capsys, monkeypatch):
    store, pythonpath = _setup_store(tmp_path)
    args = ["--store", str(store)]
    capsys.readouterr()
    assert cli_main(["docs", "list", "--format", "json", *args, "--pythonpath", pythonpath]) == 0
    assert "unresolvable" not in json.loads(capsys.readouterr().out)["documents"][0]
    sys.modules.pop("cli_v2_models", None)
    monkeypatch.setattr(sys, "path", [p for p in sys.path if not (Path(p) / "cli_v2_models.py").exists()])  # earlier tests leave their dirs on sys.path
    assert cli_main(["docs", "list", "--format", "json", *args]) == 0  # no pythonpath: the model is not found
    listed = json.loads(capsys.readouterr().out)["documents"]
    assert [d["unresolvable"] for d in listed] == ["model-not-importable"]
    sys.modules.pop("cli_v2_models", None)
    with pytest.raises(SystemExit, match="could not import model RoadmapDoc of store local: Failed to import module 'cli_v2_models': No module named 'cli_v2_models'"):
        cli_main(["docs", "show", listed[0]["name"], *args])


def _field_args(verb, value, store, pythonpath, *extra):
    return ["fields", verb, "docs/roadmap/status", value, "--store", str(store), "--pythonpath", pythonpath, *extra]


def test_fields_update_string_keeps_the_value_literal(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    assert cli_main(_field_args("update", "Uno: dos", store, pythonpath, "--string")) == 0
    capsys.readouterr()
    assert cli_main(["fields", "show", "docs/roadmap/status", "--store", str(store), "--pythonpath", pythonpath]) == 0
    assert json.loads(capsys.readouterr().out)["value"] == "Uno: dos"


def test_fields_append_string_keeps_the_value_literal(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    args = ["fields", "append", "docs/roadmap/tasks", "[a: b]", "--string", "--store", str(store), "--pythonpath", pythonpath]
    assert cli_main(args) == 0
    capsys.readouterr()
    assert cli_main(["fields", "show", "docs/roadmap/tasks", "--store", str(store), "--pythonpath", pythonpath]) == 0
    assert "[a: b]" in json.loads(capsys.readouterr().out)["value"]


def test_fields_update_and_append_accept_format(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    capsys.readouterr()
    assert cli_main(_field_args("update", '"accepted"', store, pythonpath, "--format", "json")) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["saved"] is True and payload["field"] == "status"
    args = ["fields", "append", "docs/roadmap/tasks", '"x"', "--format", "yaml", "--store", str(store), "--pythonpath", pythonpath]
    assert cli_main(args) == 0
    assert "saved: true" in capsys.readouterr().out


def _roadmap_handwritten_variant(pythonpath: str) -> tuple[str, str]:
    """(canonical, variante): una variante del render que extrae el mismo payload y que un track
    sin --canonical rechaza hoy. La línea en blanco y los espacios de más pasan el round-trip
    render_validity actual, así que la variante útil es la que suma un encabezado no declarado:
    extrae igual, `_refuse_unfit` la rechaza por ruido estructural y el render canónico la descarta."""
    import importlib.util

    from sldb.stores.documents.refuse_structural_noise import refuse_structural_noise
    from sldb.runtime.validation import extract_model_data, render_model_markdown

    spec = importlib.util.spec_from_file_location("cli_v2_models", Path(pythonpath) / "cli_v2_models.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["cli_v2_models"] = module
    spec.loader.exec_module(module)
    payload = {"title": "Roadmap", "status": "draft", "tasks": ["Ship CLI", "Write docs"], "semantic_tags": ["project.sldb.database"]}
    canonical = render_model_markdown(module.RoadmapDoc, payload)
    candidates = [
        canonical.replace("\n## Semantic Tags", "\n\n## Semantic Tags", 1),
        canonical.replace("Status: draft\n", "Status: draft  \n", 1),
        canonical.replace("- Ship CLI", "* Ship CLI", 1),
        canonical.replace("\n## Semantic Tags", "\n\n## Notas\n\ntexto libre\n\n## Semantic Tags", 1),
    ]
    for variant in candidates:
        if variant == canonical:
            continue
        try:
            extracted = extract_model_data(module.RoadmapDoc, variant)
        except Exception:  # noqa: BLE001 - una variante que no extrae no sirve para este test
            continue
        if extracted != payload:
            continue
        try:
            refuse_structural_noise(module.RoadmapDoc, variant, "handwritten")
        except Exception:  # noqa: BLE001 - solo sirve una variante que el track de hoy rechaza
            return canonical, variant
    raise AssertionError("ninguna variante no canónica extrae el payload de RoadmapDoc y es rechazada hoy")


def _track_args(path: Path, store: Path, pythonpath: str, *extra: str) -> list[str]:
    return ["docs", "track", str(path), "--model", "RoadmapDoc", "--store", str(store), "--pythonpath", pythonpath, *extra]


def test_docs_track_canonical_rewrites_a_hand_written_file_and_prints_the_diff(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    canonical, variant = _roadmap_handwritten_variant(pythonpath)
    target = store.parent / "handwritten.md"
    target.write_text(variant, encoding="utf-8")
    capsys.readouterr()
    assert cli_main(_track_args(target, store, pythonpath, "--canonical")) == 0
    out = capsys.readouterr().out
    assert "(canonical)" in out and "@@" in out
    assert target.read_text(encoding="utf-8") == canonical


def test_docs_track_canonical_refuses_an_unextractable_file_and_leaves_it_intact(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    target = store.parent / "handwritten.md"
    original = "esto no es un roadmap\n"
    target.write_text(original, encoding="utf-8")
    capsys.readouterr()
    with pytest.raises(SystemExit) as exc:
        cli_main(_track_args(target, store, pythonpath, "--canonical"))
    assert "cannot extract" in str(exc.value.code) and "RoadmapDoc" in str(exc.value.code)
    assert target.read_text(encoding="utf-8") == original


def test_docs_track_without_canonical_rejects_the_same_hand_written_file(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    _, variant = _roadmap_handwritten_variant(pythonpath)
    target = store.parent / "handwritten.md"
    target.write_text(variant, encoding="utf-8")
    capsys.readouterr()
    with pytest.raises(SystemExit):
        cli_main(_track_args(target, store, pythonpath))
    assert target.read_text(encoding="utf-8") == variant


def test_docs_track_canonical_on_an_already_canonical_file(tmp_path, capsys):
    store, pythonpath = _setup_store(tmp_path)
    canonical, _ = _roadmap_handwritten_variant(pythonpath)
    target = store.parent / "handwritten.md"
    target.write_text(canonical, encoding="utf-8")
    capsys.readouterr()
    assert cli_main(_track_args(target, store, pythonpath, "--canonical")) == 0
    assert "already canonical" in capsys.readouterr().out
    assert target.read_text(encoding="utf-8") == canonical


