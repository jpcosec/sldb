"""Executable evaluation and parity suite: sldb spec vs. kimun kernel on synthetic data."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

from sldb import api
from sldb.runtime.validation import extract_model_data, render_model_markdown
from tests.fixtures.kernel_eval.corpus import build_synthetic_workspace
from tests.fixtures.kernel_eval.models import SpecTaskDoc, WorkItemDoc

SLDB_ROOT = Path(__file__).resolve().parents[2]
SLDB_SRC = SLDB_ROOT / "src"
KIMUN_ROOT = Path("/home/jp/proyectos/kimun")
KIMUN_BIN = KIMUN_ROOT / "bin" / "kimun"
KIMUN_POD = KIMUN_ROOT / "pods" / "treesitter" / "target" / "release" / "pod-kimun-treesitter"
MEMCAP = Path.home() / "bin" / "memcap"
LOCK_FILE = "/tmp/kimun-bb.lock"

pytestmark = pytest.mark.skipif(
    not (KIMUN_BIN.is_file() and KIMUN_POD.is_file()),
    reason="kimun checkout or built tree-sitter pod not present on this host",
)


def _run_sldb(cwd: Path, home: Path, *args: str, ok: bool = True) -> subprocess.CompletedProcess:
    env = {**os.environ, "PYTHONPATH": f"{SLDB_SRC}:{SLDB_ROOT}", "HOME": str(home)}
    done = subprocess.run(
        [sys.executable, "-m", "sldb", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    if ok:
        assert done.returncode == 0, f"sldb {' '.join(args)} failed ({done.returncode}):\n{done.stdout}\n{done.stderr}"
    return done


def _run_kimun(cwd: Path, home: Path, *args: str, ok: bool = True) -> tuple[subprocess.CompletedProcess, float]:
    cmd: list[str] = []
    if shutil.which("flock"):
        cmd.extend(["flock", LOCK_FILE])
    cmd.extend(["env", f"KIMUN_POD={KIMUN_POD}"])
    if MEMCAP.is_file():
        cmd.extend([str(MEMCAP), "3"])
    cmd.extend([str(KIMUN_BIN), *args])

    env = {**os.environ, "HOME": str(home), "KIMUN_POD": str(KIMUN_POD)}
    t0 = time.monotonic()
    done = subprocess.run(
        cmd,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    elapsed_ms = (time.monotonic() - t0) * 1000.0
    if ok:
        assert done.returncode == 0, f"kimun {' '.join(args)} failed ({done.returncode}):\n{done.stdout}\n{done.stderr}"
    return done, elapsed_ms


def _kimun_eval(cwd: Path, home: Path, expr: str, ok: bool = True) -> tuple[dict, float]:
    proc, ms = _run_kimun(cwd, home, "eval", "--memory", "--", expr, ok=ok)
    payload = json.loads(proc.stdout)
    return payload, ms


@pytest.fixture(scope="session")
def synthetic_template(tmp_path_factory: pytest.TempPathFactory) -> Path:
    base = tmp_path_factory.mktemp("kernel-eval-template")
    repo = base / "repo"
    build_synthetic_workspace(repo, sldb_src=SLDB_SRC)
    return repo


@pytest.fixture
def workspace(synthetic_template: Path, tmp_path: Path) -> tuple[Path, Path]:
    repo = tmp_path / "repo"
    home = tmp_path / "home"
    home.mkdir()
    shutil.copytree(synthetic_template, repo, symlinks=True)
    return repo, home


# ---------------------------------------------------------------------------
# 1. Baseline behaviour in sldb (GRA, ANC, PRO, ACC, E2E)
# ---------------------------------------------------------------------------


def test_sldb_synthetic_store_roundtrip_rules_and_edges(workspace: tuple[Path, Path]) -> None:
    """[GRA/PRO/ACC/E2E] Synthetic store extracts, round-trips, detects dangling refs, and evaluates rules."""
    repo, home = workspace
    store = repo / ".sldb"

    # Extract + render round-trip preserves normalized validator value ("  OPEN " -> "open").
    alpha_text = (repo / "docs" / "items" / "item-alpha.md").read_text(encoding="utf-8")
    alpha_data = extract_model_data(WorkItemDoc, alpha_text)
    assert alpha_data["status"] == "open"
    rerendered = render_model_markdown(WorkItemDoc, alpha_data)
    assert extract_model_data(WorkItemDoc, rerendered) == alpha_data

    beta_text = (repo / "docs" / "items" / "task-beta.md").read_text(encoding="utf-8")
    beta_data = extract_model_data(SpecTaskDoc, beta_text)
    assert beta_data["owner"] == "alice"
    assert beta_data["depends_on"] == ["WorkItemDoc:item-alpha"]

    # Store check passes on clean baseline; rules_check passes on intact ReviewNoteDoc.
    chk = json.loads(_run_sldb(repo, home, "stores", "check", "--format", "json").stdout)
    assert chk["valid"] is True
    assert chk["damaged"] == 0
    assert api.rules_check(store, pythonpath=str(SLDB_ROOT)) == []

    # Edge index reports the dangling reference in task-gamma and edges check passes cleanly.
    edge_report = api.check_edges(store)
    assert edge_report.errors == []
    edge_index = api.load_edge_index(store)
    assert any(
        u.source == "SpecTaskDoc:task-gamma" and u.target == "WorkItemDoc:missing-item"
        for u in edge_index.unresolved_references
    )


def test_sldb_detects_external_edit_and_breaks_doc_anchor(workspace: tuple[Path, Path]) -> None:
    """[ANC/PRO/E2E-1] External edit to task-beta triggers stores check data_mutation and rule-reviewed-active."""
    repo, home = workspace
    store = repo / ".sldb"
    beta = repo / "docs" / "items" / "task-beta.md"
    beta.write_text(
        beta.read_text(encoding="utf-8").replace(
            "Demonstrate synthetic evaluation across sldb and kimun.",
            "Edited externally without updating review anchor.",
        ),
        encoding="utf-8",
    )

    chk = json.loads(_run_sldb(repo, home, "stores", "check", "--format", "json", ok=False).stdout)
    assert chk["damaged"] == 1
    assert any(
        a["code"] == "store/data-mutation" and a["subject"] == "SpecTaskDoc:task-beta"
        for a in chk["alerts"]
    )
    api.update_store_indexes(store, str(SLDB_ROOT))
    findings = api.rules_check(store, pythonpath=str(SLDB_ROOT))
    assert any(f.code == "rules/rule-reviewed-active" and f.subject == "SpecTaskDoc:task-beta" for f in findings)


# ---------------------------------------------------------------------------
# 2. Capabilities already solved by kimun on the same synthetic files
# ---------------------------------------------------------------------------


def test_kimun_reads_declarations_literals_and_terms(workspace: tuple[Path, Path]) -> None:
    """[GRA/ARB] kimun parses kimun/eval_core.clj, relations, typed literals, and anchors via tree-sitter."""
    repo, home = workspace
    read_proc, ms_read = _run_kimun(repo, home, "declare", "read")
    read_data = json.loads(read_proc.stdout)["data"]
    assert read_data["summary"]["propositions"] >= 4
    assert read_data["summary"]["relations"] == 4
    assert "depends-on" in read_data["files"][0]["relations"]
    assert ms_read > 0

    hooks_res, _ = _kimun_eval(repo, home, "(count (hooks))")
    assert hooks_res["data"]["value"] == 2

    terms_proc, _ = _run_kimun(repo, home, "declare", "terms")
    terms_json = json.dumps(json.loads(terms_proc.stdout))
    assert "GoalSection" in terms_json
    assert "task-beta" in terms_json

    about_proc, _ = _run_kimun(repo, home, "declare", "about", "task-beta")
    about_text = about_proc.stdout
    assert "2026-11-30" in about_text
    assert "evaluacion" in about_text


def test_kimun_anchoring_e2e_1_and_e2e_2_on_markdown_sections(workspace: tuple[Path, Path]) -> None:
    """[ANC/SOS/E2E-1/E2E-2] Unrelated section edits stay intact; anchored section edits report :mutated."""
    repo, home = workspace
    beta = repo / "docs" / "items" / "task-beta.md"

    baseline = json.loads(_run_kimun(repo, home, "declare", "anchors")[0].stdout)["data"]
    assert baseline["summary"]["by-status"].get("resolved", 0) >= 3
    assert baseline["summary"]["by-status"].get("unresolved", 0) == 0

    # E2E-2: edit unanchored "## Extra Notes" section -> anchors stay intact.
    beta.write_text(
        beta.read_text(encoding="utf-8").replace("Unmodeled section text.", "Extra notes edited safely."),
        encoding="utf-8",
    )
    after_unrelated = json.loads(_run_kimun(repo, home, "declare", "anchors")[0].stdout)["data"]
    assert after_unrelated["summary"]["by-status"] == baseline["summary"]["by-status"]

    # E2E-1: edit anchored "## Goal" section -> anchor detects mutation against committed baseline.
    beta.write_text(
        beta.read_text(encoding="utf-8").replace(
            "Demonstrate synthetic evaluation across sldb and kimun.",
            "Goal changed outside kimun.",
        ),
        encoding="utf-8",
    )
    anchors_res, _ = _kimun_eval(repo, home, '(anchors {:path "docs/items/task-beta.md" :since "HEAD"})')
    assert anchors_res["ok"] is True
    rows = anchors_res["data"]["value"]
    assert any(r.get("status") == "mutated" for r in rows), f"Expected mutated anchor row, got: {rows}"


def test_kimun_projection_write_concurrency_and_conflict_e2e_4_e2e_5(workspace: tuple[Path, Path]) -> None:
    """[PRO/E2E-4/E2E-5] write-file! merges non-overlapping edits and rejects true clashes without corrupting disk."""
    repo, home = workspace
    notes = repo / "docs" / "items" / "merge-note.md"
    initial = "# Merge Note\n\nLine A.\n\nLine B.\n"
    notes.write_text(initial, encoding="utf-8")

    seen_res, _ = _kimun_eval(repo, home, '(decompose-doc "docs/items/merge-note.md")')
    h0 = seen_res["data"]["value"]["content-hash"]
    base = seen_res["data"]["value"]["content"]

    # Non-overlapping external edit (Line B) + our edit (Line A) -> 3-way merge succeeds (E2E-4).
    notes.write_text("# Merge Note\n\nLine A.\n\nLine B external.\n", encoding="utf-8")
    ours = base.replace("Line A.", "Line A ours.")
    expr_merge = (
        f'(write-file! "docs/items/merge-note.md" {json.dumps(ours)} '
        f'{{:expected-hash {json.dumps(h0)} :base {json.dumps(base)}}})'
    )
    res_merge, _ = _kimun_eval(repo, home, expr_merge)
    assert res_merge["ok"] is True
    assert res_merge["data"]["value"]["merged"] is True
    merged_text = notes.read_text(encoding="utf-8")
    assert "Line A ours." in merged_text
    assert "Line B external." in merged_text

    # Overlapping edit on the same line -> authoring/conflict, disk untouched (E2E-5).
    h1 = res_merge["data"]["value"]["document"]["content-hash"]
    base1 = res_merge["data"]["value"]["document"]["content"]
    notes.write_text(base1.replace("Line A ours.", "Line A external."), encoding="utf-8")
    before_conflict = notes.read_text(encoding="utf-8")
    clash_ours = base1.replace("Line A ours.", "Line A conflicting.")
    expr_clash = (
        f'(write-file! "docs/items/merge-note.md" {json.dumps(clash_ours)} '
        f'{{:expected-hash {json.dumps(h1)} :base {json.dumps(base1)}}})'
    )
    res_clash, _ = _kimun_eval(repo, home, expr_clash, ok=False)
    assert res_clash["ok"] is False
    assert res_clash["error"]["type"] == "authoring/conflict"
    assert notes.read_text(encoding="utf-8") == before_conflict


def test_kimun_query_and_action_hooks_e2e_6(workspace: tuple[Path, Path]) -> None:
    """[CON/ACC/E2E-6] Pure queries do not mutate facts; hooks reject bad writes and emit :proposed."""
    repo, home = workspace
    beta = repo / "docs" / "items" / "task-beta.md"
    before = beta.read_text(encoding="utf-8")

    # :before-write reject hook blocks FORBIDDEN write and preserves file on disk.
    rej, _ = _kimun_eval(
        repo,
        home,
        '(write-file! "docs/items/task-beta.md" "# Beta task\\n\\nFORBIDDEN\\n")',
        ok=False,
    )
    assert rej["ok"] is False
    assert rej["error"]["type"] == "action/rejected"
    assert beta.read_text(encoding="utf-8") == before

    # Pure Datalog query leaves proposal count untouched; run-hook creates signed :proposed fact.
    res, ms_eval = _kimun_eval(
        repo,
        home,
        """
        (let [p0 (count (proposals))
              _  (q {:r "eval.core/depends-on"})
              p1 (count (proposals))
              r  (run-hook "propose-review-on-open")
              p2 (proposals)]
          {:before p0 :after-query p1 :status (:status r) :proposals (count p2) :by (:by (first p2))})
        """,
    )
    assert res["ok"] is True
    val = res["data"]["value"]
    assert val["before"] == 0
    assert val["after-query"] == 0
    assert val["status"] == "proposed"
    assert val["proposals"] == 1
    assert val["by"] == 'hook propose-review-on-open (declared by eval-suite)'
    assert ms_eval > 0


def test_kimun_rdf_turtle_compilation_is_deterministic(workspace: tuple[Path, Path]) -> None:
    """[PRO] Deterministic Clojure->TriG compilation yields identical bytes on repeated runs."""
    repo, home = workspace
    res, _ = _kimun_eval(
        repo,
        home,
        """
        (let [a (export-rdf {:format :trig})
              b (export-rdf {:format :trig})]
          {:equal (= (:text a) (:text b))
           :triples (:triples a)
           :has-date (clojure.string/includes? (:text a) "2026-11-30")
           :has-lang (clojure.string/includes? (:text a) "\\"evaluacion\\"@es")})
        """,
    )
    assert res["ok"] is True
    val = res["data"]["value"]
    assert val["equal"] is True
    assert val["triples"] > 0
    assert val["has-date"] is True
    assert val["has-lang"] is True


def test_measure_cli_cold_latency_baseline(workspace: tuple[Path, Path]) -> None:
    """Record cold-CLI latency baseline for sldb vs. kimun (informational threshold)."""
    repo, home = workspace
    t0 = time.monotonic()
    _run_sldb(repo, home, "stores", "check", "--format", "json")
    sldb_ms = (time.monotonic() - t0) * 1000.0
    _, kimun_ms = _run_kimun(repo, home, "declare", "read")
    assert sldb_ms > 0 and kimun_ms > 0
    print(f"\n[eval latency] sldb stores check: {sldb_ms:.1f} ms | kimun declare read: {kimun_ms:.1f} ms")


# ---------------------------------------------------------------------------
# 3. Documented gaps (strict xfail -> XPASS triggers promotion to green)
# ---------------------------------------------------------------------------


@pytest.mark.xfail(
    strict=True,
    reason="Gap 1: kimun does not yet read Python StructuredNLDoc classes + ⸢rev•…⸥ templates "
    "into class+SHACL projections (pending task-modelo-de-documento-como-proyeccion-de-clase-y-forma-shacl).",
)
def test_gap_kimun_reads_python_structured_nldoc_models_directly(workspace: tuple[Path, Path]) -> None:
    repo, home = workspace
    res, _ = _kimun_eval(
        repo,
        home,
        '(read-sldb-model "tests.fixtures.kernel_eval.models:SpecTaskDoc" "docs/items/task-beta.md")',
        ok=False,
    )
    assert res["ok"] is True


@pytest.mark.xfail(
    strict=True,
    reason="Gap 2: kimun does not reproduce sldb __contract__ hashes that depend on Pydantic "
    "defaults/before-validators (e.g., '  OPEN ' -> 'open' in WorkItemDoc).",
)
def test_gap_kimun_reproduces_pydantic_contract_hash(workspace: tuple[Path, Path]) -> None:
    repo, home = workspace
    res, _ = _kimun_eval(
        repo,
        home,
        '(sldb-contract-hash "WorkItemDoc" "docs/items/item-alpha.md")',
        ok=False,
    )
    assert res["ok"] is True


@pytest.mark.xfail(
    strict=True,
    reason="Gap 3: kimun does not parse/evaluate sldb RuleDoc predicate strings natively yet.",
)
def test_gap_kimun_evaluates_sldb_ruledoc_predicates(workspace: tuple[Path, Path]) -> None:
    repo, home = workspace
    res, _ = _kimun_eval(
        repo,
        home,
        '(eval-sldb-rule "docs/rules/rule-reviewed-active.md" "SpecTaskDoc:task-beta")',
        ok=False,
    )
    assert res["ok"] is True


@pytest.mark.xfail(
    strict=True,
    reason="Gap 4: no resident Python SDK client exists yet in sldb talking to kimun MCP/REPL over stdio/HTTP.",
)
def test_gap_python_resident_sdk_client_for_kimun() -> None:
    import sldb.kimun_client  # type: ignore[import-not-found]  # noqa: F401
