"""The CLI used from outside, as a user would: `python -m sldb` in a subprocess, on a small store
built here (never the project's store), with `HOME` pointed at a temporary directory so the global
catalog is not touched.

Each test states a property of an operation, not a sample of its output:

- text: `text_extract` after `text_render` gives back the data;
- writes: after every write, `stores_check` still passes and a read returns what was written;
- an edit made outside sldb is seen by `stores_check` and absorbed by `stores_update`;
- derived state: `stores_rebuild_index` is idempotent; `documents_move` keeps the store whole;
- every leaf command of today's CLI answers `--help`.

The tests name operations by their canonical name in docs/architecture/command-taxonomy.md;
`OPS` is the only place that knows how today's CLI spells each one. If the face changes (fewer
commands, JSON payloads, fastmcp), `OPS` changes and the properties stay. These are the tests of
full use of the CLI that JP asked for on 2026-11-30.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
TAXONOMY = ROOT / "docs" / "architecture" / "command-taxonomy.md"
MODEL = "guide_model:SLDBGuide"
DOC = "docs/guia.md"
PY = ("--pythonpath", ".")

#: Canonical operation -> how today's CLI spells it. Arguments are appended after it.
OPS: dict[str, tuple[str, ...]] = {
    "text_render": ("render", MODEL),
    "text_extract": ("extract", MODEL),
    "text_roundtrip_check": ("validate", MODEL),
    "stores_init": ("stores", "init"),
    "stores_check": ("stores", "check"),
    "stores_update": ("stores", "update"),
    "stores_rebuild_index": ("stores", "rebuild-index"),
    "models_register": ("models", "add", *PY),
    "models_read": ("models", "show"),
    "models_reindex": ("models", "update"),
    "models_create": ("models", "create"),
    "models_fields_add": ("models", "fields", "add", *PY),
    "models_validate": ("models", "validate", *PY),
    "documents_update": ("docs", "update", *PY),
    "tags_equivalent_add": ("semantic", "equivalent", "add"),
    "predicates_create": ("predicates", "add"),
    "predicates_list": ("predicates", "list"),
    "predicates_read": ("predicates", "show"),
    "predicates_delete": ("predicates", "remove"),
    "predicates_export": ("predicates", "export"),
    "predicates_sync": ("predicates", "sync"),
    "predicates_validate": ("predicates", "validate"),
    "selfdoc_sync": ("selfdoc", "sync", *PY),
    "documents_create": ("docs", "create", *PY),
    "documents_list": ("docs", "list"),
    "documents_select": ("docs", "select"),
    "documents_track": ("docs", "track", *PY),
    "documents_untrack": ("docs", "untrack"),
    "documents_delete": ("docs", "delete"),
    "documents_replace_text": ("docs", "replace", *PY),
    "documents_move": ("move",),
    "documents_ast": ("ast", "show", *PY),
    "documents_history": ("docs", "history"),
    "fields_read": ("fields", "show", *PY),
    "fields_set": ("fields", "update", *PY),
    "fields_remove": ("fields", "remove", *PY),
    "fields_list_edit": ("fields", "append", *PY),
    "sections_read": ("sections", "show", *PY),
    "search": ("find",),
    "relation_types_init": ("edges", "init"),
    "edges_rebuild": ("edges", "rebuild"),
    "edges_check": ("edges", "check"),
    "edges_read": ("edges", "show"),
}


def op(cwd: Path, name: str, *args: str, ok: bool = True) -> subprocess.CompletedProcess:
    """Run operation `name` through today's CLI in `cwd`; with `ok`, fail on a non-zero exit."""
    argv = [*OPS[name], *args]
    env = {**os.environ, "PYTHONPATH": str(SRC), "HOME": str(cwd.parent / "home")}
    done = subprocess.run([sys.executable, "-m", "sldb", *argv], cwd=cwd, env=env,
                          capture_output=True, text=True, timeout=120)
    if ok:
        assert done.returncode == 0, f"{name}: sldb {' '.join(argv)} -> {done.returncode}\n{done.stdout}\n{done.stderr}"
    return done


def spelled(cwd: Path, *argv: str, ok: bool = True) -> subprocess.CompletedProcess:
    """A second spelling the CLI has today for an operation `OPS` already names (taxonomy: dup)."""
    env = {**os.environ, "PYTHONPATH": str(SRC), "HOME": str(cwd.parent / "home")}
    done = subprocess.run([sys.executable, "-m", "sldb", *argv], cwd=cwd, env=env, capture_output=True, text=True, timeout=120)
    if ok:
        assert done.returncode == 0, f"sldb {' '.join(argv)} -> {done.returncode}\n{done.stdout}\n{done.stderr}"
    return done


def op_json(cwd: Path, name: str, *args: str):
    return json.loads(op(cwd, name, *args, "--format", "json").stdout)


def field(cwd: Path, name: str):
    return op_json(cwd, "fields_read", f"docs/guia/{name}")["value"]


def store_is_whole(cwd: Path) -> bool:
    return json.loads(op(cwd, "stores_check", "--format", "json", ok=False).stdout)["valid"]


def listed(cwd: Path) -> list[tuple[str, str, str]]:
    return [(d["name"], d["model"], d["path"]) for d in op_json(cwd, "documents_list")["documents"]]


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def sldb_env(home: Path) -> dict[str, str]:
    return {**os.environ, "PYTHONPATH": str(SRC), "HOME": str(home)}


@pytest.fixture(scope="session")
def template(tmp_path_factory) -> Path:
    """A git repo with the bundled example model registered and one document: built once."""
    base = tmp_path_factory.mktemp("cli-template")
    repo = base / "repo"
    repo.mkdir()
    (base / "home").mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "t@t")
    git(repo, "config", "user.name", "t")
    subprocess.run([sys.executable, "-m", "sldb", "example"], cwd=repo, env=sldb_env(base / "home"),
                   check=True, capture_output=True)
    for name in ("guide_model.py", "guide.data.yaml"):
        shutil.copy(repo / "sldb_example" / name, repo / name)
    shutil.rmtree(repo / "sldb_example")
    op(repo, "stores_init")
    op(repo, "models_register", MODEL)
    op(repo, "documents_create", "--model", "SLDBGuide", "-o", DOC, "--name", "guia", "guide.data.yaml")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "base")
    return repo


@pytest.fixture
def repo(template, tmp_path) -> Path:
    """A private copy of the template, so each test may write."""
    copy = tmp_path / "repo"
    shutil.copytree(template, copy, symlinks=True)
    (tmp_path / "home").mkdir()
    return copy


def test_every_operation_used_here_is_in_the_taxonomy():
    rows = re.findall(r"^\| ([a-z_]+) \| (?:0a|0b|1|2|3|caras) \|", TAXONOMY.read_text(encoding="utf-8"), re.M)
    assert sorted(set(OPS) - set(rows)) == []


def test_the_template_store_is_whole(repo):
    assert store_is_whole(repo)
    assert listed(repo) == [("guia", "SLDBGuide", DOC)]


def test_extract_after_render_gives_back_the_data(repo):
    op(repo, "text_render", "guide.data.yaml", "out.md", *PY)
    op(repo, "text_extract", "out.md", "out.yaml", *PY)
    data = yaml.safe_load((repo / "guide.data.yaml").read_text())
    assert yaml.safe_load((repo / "out.yaml").read_text()) == data
    assert op_json(repo, "text_roundtrip_check", "--input", DOC, *PY)["valid"] is True


@pytest.mark.parametrize("write, args, read, expected", [
    ("fields_set", ("docs/guia/title", "Otro título"), "title", "Otro título"),
    ("fields_list_edit", ("docs/guia/benefits", "Uno más"), "benefits", "Uno más"),
    ("documents_replace_text", ("guia", "--old", "human-friendly source of truth", "--new", "fuente amable",
                                "--count", "1"), "intro", "fuente amable"),
])
def test_a_write_is_read_back_and_leaves_the_store_whole(repo, write, args, read, expected):
    op(repo, write, *args)
    assert expected in field(repo, read)
    assert store_is_whole(repo)


def test_untrack_then_track_keeps_the_file_and_the_payload(repo):
    before = field(repo, "title")
    op(repo, "documents_untrack", "guia")
    assert (repo / DOC).is_file()
    assert listed(repo) == []
    op(repo, "documents_track", DOC, "--model", "SLDBGuide", "--name", "guia")
    assert field(repo, "title") == before
    assert store_is_whole(repo)


def test_delete_removes_the_file_and_the_document_only_when_confirmed(repo):
    assert op(repo, "documents_delete", "guia", ok=False).returncode != 0
    assert (repo / DOC).is_file() and store_is_whole(repo)
    op(repo, "documents_delete", "guia", "--yes")
    assert not (repo / DOC).exists()
    assert listed(repo) == []
    assert store_is_whole(repo)


def test_an_edit_outside_sldb_is_absorbed_on_the_next_read(repo):
    """The SQLite index re-indexes a file whose mtime/size and hash moved on the next read
    (2026-12-07): no `stores update` in between. `stores update` still runs and changes nothing."""
    path = repo / DOC
    path.write_text(path.read_text().replace("# SLDB Example Guide", "# Editada a mano"))
    assert field(repo, "title") == "Editada a mano"
    assert store_is_whole(repo)
    op(repo, "stores_update")
    assert store_is_whole(repo)
    assert field(repo, "title") == "Editada a mano"


def test_refusing_a_write_leaves_file_and_store_as_they_were(repo):
    text = (repo / DOC).read_text()
    refused = op(repo, "fields_remove", "docs/guia/benefits", ok=False)
    assert refused.returncode != 0
    assert (repo / DOC).read_text() == text
    assert store_is_whole(repo)


@pytest.mark.xfail(strict=True, reason="removing a required field shows pydantic's raw "
                   "validation error instead of saying the field is required (2026-11-30)")
def test_refusing_a_required_field_removal_says_why(repo):
    refused = op(repo, "fields_remove", "docs/guia/benefits", ok=False)
    assert "validation error" not in refused.stdout + refused.stderr


def test_fields_remove_without_value_deletes_the_field(repo):
    """`fields remove` takes no `value`: it needs none, so its --help does not list one."""
    assert "value" not in spelled(repo, "fields", "remove", "--help").stdout
    assert "example" in field(repo, "frontmatter")
    op(repo, "fields_remove", "docs/guia/frontmatter/example")
    assert "example" not in field(repo, "frontmatter")
    assert store_is_whole(repo)


def test_move_keeps_the_store_whole_and_follows_the_file(repo):
    op(repo, "documents_move", DOC, "docs/sub/guia.md")
    assert (repo / "docs/sub/guia.md").is_file() and not (repo / DOC).exists()
    assert [path for _, _, path in listed(repo)] == ["docs/sub/guia.md"]
    assert store_is_whole(repo)


def test_rebuild_index_is_idempotent(repo):
    def snapshot() -> tuple[dict[str, bytes], dict]:
        """The files of `.sldb/` but the SQLite index, whose bytes move on any checkpoint, and
        the index's rows through the API (2026-12-07: the index left the YAML files)."""
        from sldb.store.io.index_documents import contents

        files = {str(p.relative_to(repo)): p.read_bytes() for p in sorted((repo / ".sldb").rglob("*")) if p.is_file() and not p.name.startswith("index.sqlite")}
        return files, contents(repo / ".sldb")

    op(repo, "stores_rebuild_index")
    first = snapshot()
    op(repo, "stores_rebuild_index")
    second = snapshot()
    assert second == first
    assert store_is_whole(repo)


def test_reads_name_the_document(repo):
    assert any(r["name"] == "guia" for r in op_json(repo, "search", "guia")["results"])
    assert op_json(repo, "sections_read", "guia")["sections"]
    assert op_json(repo, "models_read", "SLDBGuide")["model"]["name"] == "SLDBGuide"
    assert op_json(repo, "documents_select", "--model", "SLDBGuide")
    assert op_json(repo, "documents_ast", "docs/guia")


def test_edges_are_valid_after_init_and_rebuild(repo):
    op(repo, "relation_types_init")
    op(repo, "edges_rebuild")
    op(repo, "edges_check")
    edges = json.loads(op(repo, "edges_read", "SLDBGuide:guia").stdout)
    assert any(e["relation"] == "has_section" for e in edges)


def test_history_lists_the_committed_versions(repo):
    op(repo, "fields_set", "docs/guia/title", "Segunda")
    git(repo, "commit", "-qam", "segunda")
    assert len(op_json(repo, "documents_history", "guia")["entries"]) >= 2


HELP_ALL = """
import argparse, sys
from sldb.cli import main
from sldb.cli.parser import build_parser
leaves = []
def walk(p, path):
    subs = [a for a in p._actions if isinstance(a, argparse._SubParsersAction)]
    if not subs:
        leaves.append(path)
    for a in subs:
        for name, sub in a.choices.items():
            walk(sub, path + [name])
walk(build_parser(), [])
bad = []
for leaf in leaves:
    try:
        code = main(leaf + ["--help"])
    except SystemExit as exit:
        code = exit.code
    if code not in (0, None):
        bad.append(" ".join(leaf))
print(len(leaves))
print("\\n".join(bad), file=sys.stderr)
"""


def test_every_leaf_command_of_todays_cli_answers_help(tmp_path):
    """Bound to today's CLI on purpose: everything the CLI offers has to answer, until it is retired."""
    (tmp_path / "home").mkdir()
    done = subprocess.run([sys.executable, "-c", HELP_ALL], cwd=tmp_path, env=sldb_env(tmp_path / "home"),
                          capture_output=True, text=True, timeout=300)
    assert done.returncode == 0, done.stderr
    assert int(done.stdout.split()[-1]) > 100
    assert done.stderr.strip() == ""


# --- the operations whose CLI handler moved onto sldb.api (2026-11-30): same output ------------

def test_models_reindex_says_updated_and_leaves_the_store_whole(repo):
    assert op(repo, "models_reindex", "SLDBGuide", *PY).stdout == "Updated 'SLDBGuide'\n"
    assert store_is_whole(repo)


def test_a_created_model_registers_once_and_takes_documents(repo):
    (repo / "f.yaml").write_text("fields:\n  - {name: title, type: str, description: Title.}\n  - {name: body, type: str, description: Body.}\n")
    (repo / "t.md").write_text("# ⸢rev•title⸥\n\n⸢rev•body⸥\n")
    assert op(repo, "models_create", "Nota", "--template", "t.md", "--fields", "f.yaml", "--output", "nota_model.py").stdout == "Wrote nota_model.py\n"
    assert op(repo, "models_register", "nota_model:Nota").stdout == "Registered 'Nota'\n"
    assert op(repo, "models_register", "nota_model:Nota").stdout == "Model 'Nota' already registered.\n"
    op(repo, "documents_create", "--model", "Nota", "-o", "notas/una.md", "--name", "una", '{"title": "Una", "body": "Texto."}')
    assert op_json(repo, "fields_read", "docs/una/title")["value"] == "Una"
    assert store_is_whole(repo)


def test_documents_update_says_updated_and_is_read_back(repo):
    data = yaml.safe_load((repo / "guide.data.yaml").read_text())
    data["title"] = "Nuevo"
    assert op(repo, "documents_update", "guia", json.dumps(data)).stdout == "Updated 'guia'\n"
    assert op_json(repo, "documents_update", "guia", json.dumps(data)) == {"updated": "guia", "model": "SLDBGuide", "path": DOC}
    assert field(repo, "title") == "Nuevo"
    assert store_is_whole(repo)


def test_semantic_map_is_the_equivalence_semantic_equivalent_add_writes(repo):
    assert spelled(repo, "stores", "semantic-map", "local.c", "global.d").stdout == "Mapped local.c <-> global.d\n"
    assert op(repo, "tags_equivalent_add", "local.c", "global.d").stdout == "Nothing to change.\n"
    assert op(repo, "tags_equivalent_add", "global.d", "local.c").stdout == "Nothing to change.\n"


def test_predicates_round_trip_through_their_file(repo):
    assert op(repo, "predicates_create", "depende", "--axis", "x", "--description", "d").stdout == "Registered predicate 'depende'\n"
    assert op(repo, "predicates_read", "depende").stdout == "depende | X | d\n"
    assert "depende" in [p["name"] for p in op_json(repo, "predicates_list")["predicates"]]
    assert op(repo, "predicates_export", "--file", "pred.yaml").stdout == "Exported predicates to pred.yaml\n"
    assert op(repo, "predicates_delete", "depende").stdout == "Removed predicate 'depende'\n"
    assert op(repo, "predicates_sync", "--file", "pred.yaml").stdout == "created: depende; updated: -; removed: -\n"
    assert op(repo, "predicates_sync", "--file", "pred.yaml").stdout == "created: -; updated: -; removed: -\n"
    assert op(repo, "predicates_validate").stdout == "PASS: predicates valid\n"


DEMO_CLI = """import argparse
def build():
    p = argparse.ArgumentParser(prog="demo", description="Demo CLI.")
    s = p.add_subparsers(dest="cmd")
    s.add_parser("hola", help="Say hello.").add_argument("name", help="Who.")
    s.add_parser("chao", help="Say bye.")
    return p
"""


def test_selfdoc_sync_writes_the_reference_once(repo):
    (repo / "mycli.py").write_text(DEMO_CLI)
    first = json.loads(op(repo, "selfdoc_sync", "--factory", "mycli:build", "--system", "demo").stdout)
    assert (first["written"], first["errors"]) == (4, [])
    assert sorted(p.name for p in (repo / "knowledge").rglob("*.md")) == ["cmd-demo-chao.md", "cmd-demo-hola.md", "surface-demo-chao.md", "surface-demo-hola.md"]
    assert json.loads(op(repo, "selfdoc_sync", "--factory", "mycli:build", "--system", "demo").stdout)["written"] == 0
    assert store_is_whole(repo)


def _nota(repo: Path, fields: str, name: str = "Nota", template: str = "# ⸢rev•title⸥\n\n⸢rev•body⸥\n") -> subprocess.CompletedProcess:
    (repo / f"{name}.fields.yaml").write_text(fields)
    (repo / f"{name}.md").write_text(template)
    return op(repo, "models_create", name, "--template", f"{name}.md", "--fields", f"{name}.fields.yaml", "--output", f"{name.lower()}_model.py")


def test_a_created_model_takes_optional_numbers_enums_and_a_family(repo):
    fields = ("family: notas\nfields:\n  - {name: title, type: str, description: Title.}\n"
              "  - {name: body, type: str, description: Body.}\n"
              "  - {name: score, type: float | None, default: null, description: Score.}\n"
              "  - {name: kind, type: \"Literal['a', 'b']\", default: a, description: Kind.}\n")
    template = "# ⸢rev•title⸥\n\n⸢rev•body⸥\n\n## Score\n\n⸢rev•score⸥\n\n## Kind\n\n⸢rev•kind⸥\n"
    assert _nota(repo, fields, template=template).stdout == "Wrote nota_model.py\n"
    source = (repo / "nota_model.py").read_text()
    assert "score: float | None = Field(default=None" in source and "__family__ = 'notas'" in source
    op(repo, "models_register", "nota_model:Nota")
    op(repo, "documents_create", "--model", "Nota", "-o", "notas/una.md", "--name", "una", '{"title": "Una", "body": "Texto.", "score": 2.5, "kind": "b"}')
    assert op_json(repo, "fields_read", "docs/una/score")["value"] == 2.5
    assert store_is_whole(repo)


def test_a_created_model_extends_a_registered_base(repo):
    _nota(repo, "fields:\n  - {name: title, type: str, description: Title.}\n  - {name: body, type: str, description: Body.}\n")
    op(repo, "models_register", "nota_model:Nota")
    (repo / "Hija.fields.yaml").write_text("base: Nota\nfields:\n  - {name: extra, type: int, default: 0, description: Extra.}\n")
    (repo / "Hija.md").write_text("# ⸢rev•title⸥\n\n⸢rev•body⸥\n\n## Extra\n\n⸢rev•extra⸥\n")
    op(repo, "models_create", "Hija", "--template", "Hija.md", "--fields", "Hija.fields.yaml", "--output", "hija_model.py", *PY)
    assert "from nota_model import Nota" in (repo / "hija_model.py").read_text()
    op(repo, "models_register", "hija_model:Hija")
    assert store_is_whole(repo)


def test_promoting_a_draft_says_updated_and_pass_and_takes_the_new_field(repo):
    _nota(repo, "fields:\n  - {name: title, type: str, description: Title.}\n  - {name: body, type: str, description: Body.}\n")
    op(repo, "models_register", "nota_model:Nota")
    op(repo, "models_fields_add", "Nota", "tag", "--type", "str", "--description", "Tag.", "--default", '""')
    assert op(repo, "models_validate", "Nota", "--promote").stdout == "Updated 'Nota'\nPASS: validated draft for 'Nota'\n"
    assert not (repo / "nota_model.py.temp").exists() and "tag: str" in (repo / "nota_model.py").read_text()
    assert store_is_whole(repo)
