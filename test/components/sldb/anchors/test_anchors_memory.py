"""Guard (task anchors-check memory): with the source files fixed, `anchors check`'s peak
memory must not grow with the number of anchors, and its time must stay bounded.

The corpus is synthetic (tmp_path): 40 code symbols in one file and 40 text sections in
another, each anchored `repeats` times with a padded claim. Round 1 anchors each once,
round 4 four times (4x the anchors, the same sources). The check runs in a subprocess and
reports its own tracemalloc peak, RSS peak and elapsed time."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.anchors.record_anchor import recorded_with, symbols_of
from sldb.anchors.selection_sections import sections_of
from sldb.code.fingerprints import NORMALIZATION
from sldb.code.runtime import available
from sldb.models.code_anchor_doc import CodeAnchorDoc
from sldb.runtime.validation import render_model_markdown

pytestmark = pytest.mark.skipif(not available(), reason="tree-sitter runtime not installed (extra [code])")

SYMBOLS = 40
CLAIM_PAD = "y" * 30_000
RUNNER = """
import json, resource, sys, time, tracemalloc
t0 = time.time()
tracemalloc.start()
from sldb.anchors.check_anchors import check_anchors
from sldb.stores.check_doc_anchors import check_doc_anchors
reports = check_anchors(sys.argv[1])
findings = check_doc_anchors(sys.argv[1])
_, peak = tracemalloc.get_traced_memory()
rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(json.dumps({"n": len(reports), "bad": [r.state.value for r in reports if r.state.value != "intact"],
                  "doc_findings": len(findings), "elapsed": round(time.time() - t0, 2),
                  "tracemalloc_peak_mb": round(peak / 1e6, 1), "rss_peak_mb": round(rss / 1024, 1)}))
"""


def _sources(root: Path) -> None:
    (root / "src").mkdir(parents=True)
    pad = "x" * 200
    funcs = []
    for i in range(SYMBOLS):
        body = "\n".join(f'    a{i}_{j} = "{pad}{j}"' for j in range(30))
        funcs.append(f'def f{i}():\n    """Doc f{i}."""\n{body}\n    return a{i}_0\n')
    (root / "src" / "big.py").write_text("\n\n".join(funcs), encoding="utf-8")
    sections = [f"# Sec{i}\n\n" + "\n".join(f"line {i} {j} {pad}" for j in range(10)) + "\n" for i in range(SYMBOLS)]
    (root / "page.md").write_text("\n".join(sections), encoding="utf-8")


def _track(root: Path, store: Path, name: str, payload: dict) -> None:
    path = root / "anchors" / f"{name}.md"
    path.write_text(render_model_markdown(CodeAnchorDoc, payload) + "\n", encoding="utf-8")
    api.track_document_file(store, "CodeAnchorDoc", path, name)


def _build(base: Path, repeats: int) -> Path:
    root = base / f"world{repeats}"
    _sources(root)
    store = api.init_store(root).store_path
    (root / "anchors").mkdir()
    api.add_model(store, "sldb.models.code_anchor_doc:CodeAnchorDoc")
    facts = {f["qualified_name"]: f for f in symbols_of(root, "src/big.py")}
    sections = {s["title"]: s for s in sections_of((root / "page.md").read_text(encoding="utf-8"))}
    for rep in range(repeats):
        for i in range(SYMBOLS):
            f = facts[f"f{i}"]
            _track(root, store, f"a{rep}_{i}", {"ref": f"code:src/big.py::f{i}", "kind": f["kind"],
                   "seen": dict(f["fingerprints"]), "normalization": NORMALIZATION,
                   "recorded_with": recorded_with("src/big.py"), "history": [], "claim": f"c{i} {CLAIM_PAD}"})
            s = sections[f"Sec{i}"]
            _track(root, store, f"t{rep}_{i}", {"ref": f"page.md#Sec{i}", "kind": s["kind"],
                   "seen": dict(s["fingerprints"]), "normalization": NORMALIZATION,
                   "recorded_with": "markdown-sections/1 (sldb.anchors.selection_sections)",
                   "history": [], "claim": f"t{i} {CLAIM_PAD}"})
    return store


def _measure(store: Path) -> dict:
    out = subprocess.run([sys.executable, "-P", "-c", RUNNER, str(store)], capture_output=True, text=True, timeout=600)
    assert out.returncode == 0, out.stderr[-3000:]
    return json.loads(out.stdout.strip().splitlines()[-1])


def test_anchors_check_peak_memory_and_time_do_not_grow_with_anchor_count(tmp_path):
    one = _measure(_build(tmp_path, 1))
    four = _measure(_build(tmp_path, 4))
    assert one["n"] == 2 * SYMBOLS and four["n"] == 8 * SYMBOLS
    assert one["bad"] == [] and four["bad"] == [] and one["doc_findings"] == four["doc_findings"] == 0
    # 4x the anchors over the same sources: live peak is essentially flat (the reports and
    # roster records are the only per-anchor residue) and RSS does not climb with them.
    assert four["tracemalloc_peak_mb"] < one["tracemalloc_peak_mb"] + 8, (one, four)
    assert four["rss_peak_mb"] < one["rss_peak_mb"] + 40, (one, four)
    # Time is measured and bounded: no per-anchor reparse of the shared source files.
    assert four["elapsed"] < 60 and four["elapsed"] < one["elapsed"] * 4 + 20, (one, four)
