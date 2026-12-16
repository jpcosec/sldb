"""Executable evaluation and parity suite: sldb spec vs. kimun kernel on synthetic data.

The kimun side goes through kimun's own API only: the `bin/kimun` CLI (`declare`,
`extract`, `doctor`) and the SDK of `src/kimun/ops/sdk.cljc` evaluated with
`kimun eval` (`projection-report`, `projection-rules`, `write-projection!`,
`fields-remove!`, `save-many!`, `anchors`, `q`, `hooks`, `run-hook`, `proposals`,
`export-rdf`). The documents are read through `def-projection` over the real
`sldb/onto` Ring 1 package of the kimun checkout. Parity is the same capability
checked by an acceptance test, never the same bytes or spelling as sldb.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import pytest

import sldb.api as api
from sldb.runtime.validation import extract_model_data, render_model_markdown
from fixtures.kernel_eval.corpus import build_synthetic_workspace
from fixtures.kernel_eval.models import SpecTaskDoc, WorkItemDoc

SLDB_ROOT = Path(__file__).resolve().parents[3]
SLDB_SRC = SLDB_ROOT / "components"
SLDB_BASES = SLDB_ROOT / "bases"
TEST_PROJECT = SLDB_ROOT / "test" / "project"  # `fixtures.kernel_eval.models` se importa desde aquí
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
    env = {**os.environ, "PYTHONPATH": f"{SLDB_SRC}:{SLDB_BASES}:{TEST_PROJECT}:{SLDB_ROOT}", "HOME": str(home)}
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


def _kimun_value(cwd: Path, home: Path, expr: str) -> Any:
    """Value of an SDK expression that must succeed."""
    res, _ = _kimun_eval(cwd, home, expr)
    assert res["ok"] is True, res
    return res["data"]["value"]


def _kimun_json(cwd: Path, home: Path, *args: str) -> dict:
    """JSON envelope of a CLI command, whatever its exit code (doctor exits 3 on errors)."""
    proc, _ = _run_kimun(cwd, home, *args, ok=False)
    return json.loads(proc.stdout)


def _clj(text: str) -> str:
    """Clojure string literal (JSON string escapes are valid Clojure)."""
    return json.dumps(text, ensure_ascii=False)


def _pins(rows: list[dict]) -> dict[str, dict]:
    """`pins-contract` target rows of an anchors result, keyed by anchor ref."""
    return {r["ref"]: r for r in rows if r["r"] == "eval.contract/pins-contract" and r["role"] == "b"}


# Loss kinds the real `sldb/docs` package catalogs for SLDB documents
# (kimun/packages/sldb/docs/src/sldb/docs.cljc, `cataloged-losses`).
SLDB_DOC_CATALOGED_LOSSES = {
    "sldb-frontmatter-block",
    "frontmatter-comments",
    "extra-unmodeled-sections",
    "yaml-or-section-normalization",
    "whitespace-or-line-endings",
    "provenance-ids",
}
BETA = "docs/items/task-beta.md"
ALPHA = "docs/items/item-alpha.md"
GAMMA = "docs/items/task-gamma.md"


@pytest.fixture(scope="session")
def synthetic_template(tmp_path_factory: pytest.TempPathFactory) -> Path:
    base = tmp_path_factory.mktemp("kernel-eval-template")
    repo = base / "repo"
    build_synthetic_workspace(repo, sldb_src=SLDB_SRC, kimun_root=KIMUN_ROOT)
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


def test_sldb_detects_external_edit_and_breaks_doc_anchor(workspace: tuple[Path, Path], monkeypatch) -> None:
    """[ANC/PRO/E2E-1] External edit to task-beta triggers stores check data_mutation and rule-reviewed-active."""
    monkeypatch.setenv("SLDB_TRUST_CHAIN", "1")  # no stale sweep on open: the check, not a read, meets the hand edit (2026-12-07)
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
# 2. The same capabilities through kimun's own API on the same synthetic files
# ---------------------------------------------------------------------------


def test_kimun_reads_declarations_literals_and_terms(workspace: tuple[Path, Path]) -> None:
    """[GRA/ARB] `declare read|terms|about` evaluate the kimun/*.clj declarations (relations, typed literals)."""
    repo, home = workspace
    read_proc, ms_read = _run_kimun(repo, home, "declare", "read")
    read_data = json.loads(read_proc.stdout)["data"]
    by_file = {f["file"]: f for f in read_data["files"]}
    assert set(by_file["kimun/eval_core.clj"]["relations"]) == {
        "depends-on",
        "reviewed-by",
        "requires-review",
        "tag-of",
    }
    assert "pins-contract" in by_file["kimun/eval_contract.clj"]["relations"]
    assert "status" in by_file["kimun/packages/sldb/onto/src/sldb/onto.clj"]["relations"]
    assert read_data["summary"]["propositions"] >= 4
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


def test_kimun_projection_report_reads_corpus_shapes_and_dangling_refs(workspace: tuple[Path, Path]) -> None:
    """[GRA/PRO/ACC] Parity with the sldb baseline: every document reads through `def-projection`
    over `sldb/onto` (0 unreadable, only cataloged round-trip losses); SHACL flags exactly the
    dangling reference of task-gamma; `q` sees the resolved vs. dangling depends_on; `kimun extract`
    gives the field values sldb extracts."""
    repo, home = workspace
    val = _kimun_value(
        repo,
        home,
        """
        {:report (projection-report)
         :rules (projection-rules "SpecTaskDoc")
         :requires (q {:r "vocab.dcterms/requires"})}
        """,
    )
    rep = val["report"]
    assert (rep["files"], rep["read"], rep["findings"]) == (4, 4, [])
    assert {p["projection"]: (p["files"], p["unreadable"]) for p in rep["per-projection"]} == {
        "WorkItemDoc": (1, 0),
        "SpecTaskDoc": (2, 0),
        "ReviewNoteDoc": (1, 0),
    }
    assert set(rep["roundtrip-summary"]["losses-by-kind"]) <= SLDB_DOC_CATALOGED_LOSSES
    assert rep["conforms"] is False
    assert {(v["focus"], v["path"], v["value"], v["constraint"]) for v in rep["violations"]} == {
        ("at:" + GAMMA, "vocab.dcterms/requires", "WorkItemDoc:missing-item", "sh:ClassConstraintComponent")
    }

    rules = {r["key"]: r for r in val["rules"]["rules"]}
    assert rules["status"]["in"] == ["open", "active", "closed"]
    assert rules["goal"]["required?"] is True
    assert rules["depends_on"]["class"] == "sldb.onto/WorkItem"

    requires = {r["a"]["anchor"]["path"]: r["b"] for r in val["requires"]}
    assert requires == {BETA: {"anchor": {"path": ALPHA, "locator": []}}, GAMMA: "WorkItemDoc:missing-item"}
    assert {r["how"] for r in val["requires"]} == {"observed"}

    payload = _kimun_json(repo, home, "extract", "SpecTaskDoc", "--input", BETA)["data"]["payload"]
    sldb_data = extract_model_data(SpecTaskDoc, (repo / BETA).read_text(encoding="utf-8"))
    assert payload["owner"] == "alice"
    assert payload["depends_on"] == ["WorkItemDoc:item-alpha"]
    assert {k: payload[k] for k in payload} == {k: sldb_data[k] for k in payload}


def test_kimun_anchoring_e2e_1_and_e2e_2_on_markdown_sections(workspace: tuple[Path, Path]) -> None:
    """[ANC/SOS/E2E-1/E2E-2] Unrelated section edits stay intact; anchored section edits report :mutated."""
    repo, home = workspace
    beta = repo / BETA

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
    rows = _kimun_value(repo, home, f'(anchors {{:path "{BETA}" :since "HEAD"}})')
    assert any(r.get("status") == "mutated" for r in rows), f"Expected mutated anchor row, got: {rows}"


def test_kimun_contract_pin_hashes_only_contract_fields(workspace: tuple[Path, Path]) -> None:
    """[ANC] Former gap 2. sldb pins review-beta to `doc:SpecTaskDoc:task-beta@sha256:H`, H taken over
    the `__contract__` fields through pydantic. kimun pins the same fields part by part and hashes
    each part itself (estrategia.md §6.1, option a): the sldb hash bytes are not a parity target.
    Editing a non-contract field (owner) keeps every pin and its hash; editing a contract field
    (status) mutates exactly that pin."""
    repo, home = workspace
    beta = repo / BETA

    base = _pins(json.loads(_run_kimun(repo, home, "declare", "anchors")[0].stdout)["data"]["anchors"])
    assert len(base) == 5
    assert {r["status"] for r in base.values()} == {"resolved"}
    status_ref = next(ref for ref in base if '{:key ["status"]}' in ref)

    beta.write_text(beta.read_text(encoding="utf-8").replace("owner: alice", "owner: carol"), encoding="utf-8")
    after_owner = _pins(
        json.loads(_run_kimun(repo, home, "declare", "anchors", "--since", "HEAD")[0].stdout)["data"]["anchors"]
    )
    assert {ref: r["status"] for ref, r in after_owner.items()} == dict.fromkeys(base, "anchored")
    assert {ref: r["hash"] for ref, r in after_owner.items()} == {ref: r["hash"] for ref, r in base.items()}

    beta.write_text(beta.read_text(encoding="utf-8").replace("status: active", "status: closed"), encoding="utf-8")
    after_status = _pins(
        json.loads(_run_kimun(repo, home, "declare", "anchors", "--since", "HEAD")[0].stdout)["data"]["anchors"]
    )
    assert {ref for ref, r in after_status.items() if r["status"] == "mutated"} == {status_ref}


_REVIEW_STATE = """
{:status (q [:find ?a ?b :where [?p :prop/r "sldb.onto/status"] [?p :prop/a ?a] [?p :prop/b ?b]])
 :verdict (q [:find ?a ?b :where [?p :prop/r "sldb.onto/verdict"] [?p :prop/a ?a] [?p :prop/b ?b]])
 :pins (filterv #(and (= "eval.contract/pins-contract" (:r %)) (= :b (:role %))) (anchors {:since "HEAD"}))}
"""


def _unreviewed_active_tasks(state: dict) -> set[str]:
    """What rule-reviewed-active states, over kimun's answers: an active task needs an accepted
    review whose pins on it are all intact. Written by hand; compiling the RuleDoc is stage E2."""
    active = {a.removeprefix("anchor:") for a, b in state["status"] if b == "term:sldb.onto/status-active"}
    accepted = {a.removeprefix("anchor:") for a, b in state["verdict"] if b == "term:sldb.onto/verdict-accepted"}
    intact: dict[str, bool] = {}
    for row in state["pins"]:
        task = row["anchor"]["path"]
        ok = row["status"] == "anchored" and row["other"]["anchor"]["path"] in accepted
        intact[task] = intact.get(task, True) and ok
    return {t for t in active if not intact.get(t, False)}


def test_kimun_external_edit_flags_the_active_reviewed_task_e2e_1(workspace: tuple[Path, Path]) -> None:
    """[ANC/PRO/E2E-1] The edit of the sldb baseline: `kimun doctor` reports task-beta's anchors as
    repairable, and the rule-reviewed-active condition computed with `q` + `anchors` flags task-beta
    after the edit and nothing before it."""
    repo, home = workspace
    beta = repo / BETA
    assert _unreviewed_active_tasks(_kimun_value(repo, home, _REVIEW_STATE)) == set()

    beta.write_text(
        beta.read_text(encoding="utf-8").replace(
            "Demonstrate synthetic evaluation across sldb and kimun.",
            "Edited externally without updating review anchor.",
        ),
        encoding="utf-8",
    )
    doctor = _kimun_json(repo, home, "doctor")
    report = doctor["data"] if doctor["ok"] else doctor["error"]["data"]
    assert any(f["category"] == "anchors" and f["doc"] == BETA for f in report["by-severity"]["repairable"])
    assert _unreviewed_active_tasks(_kimun_value(repo, home, _REVIEW_STATE)) == {BETA}


def test_kimun_write_projection_merges_and_rejects_clashes_e2e_4_e2e_5(workspace: tuple[Path, Path]) -> None:
    """[PRO/E2E-4/E2E-5] `write-projection!` checks the value against the SHACL shape, merges a
    non-overlapping external edit (3-way, `:expected-hash` + `:base`) and refuses a same-line clash
    without touching disk; `fields-remove!` drops an optional field and the document still reads."""
    repo, home = workspace
    alpha = repo / ALPHA
    seen = _kimun_value(repo, home, f'(let [d (decompose-doc "{ALPHA}")] {{:h (:content-hash d) :base (:content d)}})')

    # sh:in rejects what sldb's pydantic before-validator would normalise ("  OPEN " -> "open").
    pristine = alpha.read_text(encoding="utf-8")
    bad, _ = _kimun_eval(repo, home, f'(write-projection! "{ALPHA}" {{:status "  OPEN "}})', ok=False)
    assert bad["ok"] is False
    assert bad["error"]["type"] == "projection/bad-value"
    assert alpha.read_text(encoding="utf-8") == pristine

    # E2E-4: external edit of the Summary + our status change -> merged, both kept.
    alpha.write_text(
        pristine.replace("Base item summary for synthetic anchor checks.", "Summary edited externally."),
        encoding="utf-8",
    )
    merged = _kimun_value(
        repo,
        home,
        f'(write-projection! "{ALPHA}" {{:status "closed"}} '
        f'{{:expected-hash {_clj(seen["h"])} :base {_clj(seen["base"])}}})',
    )
    assert (merged["merged"], merged["written"], merged["projection"]) == (True, True, "WorkItemDoc")
    merged_text = alpha.read_text(encoding="utf-8")
    assert "status: closed" in merged_text
    assert "Summary edited externally." in merged_text

    # E2E-5: external and ours change the same line -> authoring/conflict, disk untouched.
    alpha.write_text(merged_text.replace("status: closed", "status: active"), encoding="utf-8")
    before_conflict = alpha.read_text(encoding="utf-8")
    clash, _ = _kimun_eval(
        repo,
        home,
        f'(write-projection! "{ALPHA}" {{:status "open"}} '
        f'{{:expected-hash {_clj(merged["content-hash"])} :base {_clj(merged_text)}}})',
        ok=False,
    )
    assert clash["ok"] is False
    assert clash["error"]["type"] == "authoring/conflict"
    assert alpha.read_text(encoding="utf-8") == before_conflict

    after = _kimun_value(
        repo, home, f'(do (fields-remove! "{ALPHA}" [:summary]) (projection-report "WorkItemDoc"))'
    )
    assert (after["read"], after["findings"]) == (1, [])
    assert "Summary edited externally." not in alpha.read_text(encoding="utf-8")
    assert "status: active" in alpha.read_text(encoding="utf-8")


def test_kimun_query_and_action_hooks_e2e_6(workspace: tuple[Path, Path]) -> None:
    """[CON/ACC/E2E-6] :before-write hooks guard `write-projection!` and `save-many!` (all or nothing);
    pure queries do not mutate facts; a :propose hook emits a signed proposal."""
    repo, home = workspace
    beta = repo / BETA
    before = beta.read_text(encoding="utf-8")

    rej, _ = _kimun_eval(
        repo, home, f'(write-projection! "{BETA}" {{:goal "FORBIDDEN goal text for the task."}})', ok=False
    )
    assert rej["ok"] is False
    assert rej["error"]["type"] == "action/rejected"
    assert beta.read_text(encoding="utf-8") == before

    rej_many, _ = _kimun_eval(
        repo,
        home,
        '(save-many! [{:path "docs/items/new-note.md" :content "# New\\n"} '
        f'{{:path "{BETA}" :content "# Beta task\\n\\nFORBIDDEN\\n"}}])',
        ok=False,
    )
    assert rej_many["error"]["type"] == "action/rejected"
    assert beta.read_text(encoding="utf-8") == before
    assert not (repo / "docs" / "items" / "new-note.md").exists()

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
    assert val["by"] == "hook propose-review-on-open (declared by eval-suite)"
    assert ms_eval > 0


def test_kimun_rdf_turtle_compilation_is_deterministic(workspace: tuple[Path, Path]) -> None:
    """[PRO] Deterministic Clojure->TriG compilation yields identical bytes on repeated runs."""
    repo, home = workspace
    val = _kimun_value(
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
# 3. Capabilities of later stages (strict xfail: an XPASS means the stage landed)
# ---------------------------------------------------------------------------


@pytest.mark.xfail(
    strict=True,
    reason="Stage E2 (pydantic -> Ring 1 compiler): the sldb/onto shapes are hand-ported, not compiled "
    "from the pydantic models, and they diverge (status has default 'open' in WorkItemDoc but sh:minCount 1 "
    "in sldb/onto). kimun is not meant to read Python classes (estrategia.md §7).",
)
def test_gap_e2_projection_shape_compiled_from_pydantic_model(workspace: tuple[Path, Path]) -> None:
    repo, home = workspace
    rules = {r["key"]: r for r in _kimun_value(repo, home, '(projection-rules "SpecTaskDoc")')["rules"]}
    expected = {name: field.is_required() for name, field in SpecTaskDoc.model_fields.items()}
    assert {key: rule["required?"] for key, rule in rules.items()} == expected


@pytest.mark.xfail(
    strict=True,
    reason="Stage E2 (sldb predicate language -> Datalog/SHACL/hooks compiler): the RuleDoc files under "
    "docs/rules are not compiled into kimun checks, so no kimun diagnostic carries their findings.",
)
def test_gap_e2_ruledoc_predicates_compiled_into_kimun_checks(workspace: tuple[Path, Path]) -> None:
    repo, home = workspace
    beta = repo / BETA
    beta.write_text(
        beta.read_text(encoding="utf-8").replace(
            "Demonstrate synthetic evaluation across sldb and kimun.",
            "Edited externally without updating review anchor.",
        ),
        encoding="utf-8",
    )
    doctor = _kimun_json(repo, home, "doctor")
    report = doctor["data"] if doctor["ok"] else doctor["error"]["data"]
    message = "Active SpecTaskDoc requires an intact accepted ReviewNoteDoc."
    assert any(message in (f.get("detail") or "") for f in report["findings"])


@pytest.mark.xfail(
    strict=True,
    reason="Stage E1 (Python client of kimun's line protocol, one resident session per store): it does not "
    "exist yet (kimun docs/v2/12 C2 deferred; `kimun mcp` and `kimun serve` are the resident faces).",
)
def test_gap_e1_python_resident_client_for_kimun() -> None:
    import sldb.kimun_client  # type: ignore[import-not-found]  # noqa: F401
