"""Tests for Layer -1 `kimun_resident` port and Layer 0 `kimun_compiler` (Pydantic -> Ring 1)."""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import ClassVar

import pytest
from pydantic import Field

from sldb.api.kimun_bridge import (
    KimunWorkspaceBridge,
    discover_workspace_packages,
    write_kimun_lock,
)
from sldb.models.kimun_compiler import (
    compile_model_to_kimun,
    compile_models_to_package,
    write_compiled_package,
)
from sldb.models.structured_doc import StructuredNLDoc
from sldb.ports.kimun_resident import KimunResidentClient
from tests.fixtures.kernel_eval.models import SpecTaskDoc, WorkItemDoc


def _find_kimun_bin() -> str | None:
    local = Path.home() / ".local" / "bin" / "kimun"
    if local.is_file():
        return str(local)
    return shutil.which("kimun")


def test_compile_models_to_package_is_deterministic_and_catalogs_lost() -> None:
    p1 = compile_models_to_package([SpecTaskDoc, WorkItemDoc], pkg_id="eval/domain", context="eval.domain")
    p2 = compile_models_to_package([WorkItemDoc, SpecTaskDoc], pkg_id="eval/domain", context="eval.domain")

    assert p1.sha256 == p2.sha256
    assert p1.clojure_text == p2.clojure_text
    assert p1.pkg_edn == p2.pkg_edn
    assert p1.models == ["WorkItemDoc", "SpecTaskDoc"]
    assert ':default-prefix "eval"' in p1.pkg_edn
    assert "(rdfs/subClassOf eval.domain/SpecTaskDoc eval.domain/WorkItemDoc)" in p1.clojure_text
    assert "(sh/NodeShape eval.domain/SpecTaskDocShape" in p1.clojure_text
    assert any(
        item["what"] == "pydantic-validator" and item["name"] == "_normalize_status"
        for item in p1.lost
    )

    p_extra = compile_models_to_package(
        [WorkItemDoc],
        pkg_id="eval/onto",
        context="eval.onto",
        default_prefix="custom-pfx",
        extra_relations=[("depends_on", "Work item A depends on B.", ":object")],
    )
    assert ':default-prefix "custom-pfx"' in p_extra.pkg_edn
    assert '(relation depends-on "Work item A depends on B." {:kind :object})' in p_extra.clojure_text


def test_compile_model_to_kimun_records_embedded_py_marker_in_lost() -> None:
    class ScriptedDoc(StructuredNLDoc):
        __template__: ClassVar[str] = "# ⸢rev•title⸥\n\n⸢py•render_summary⸥\n"
        title: str = Field(description="Document title.")

    pkg = compile_model_to_kimun(ScriptedDoc)
    assert any(
        item["what"] == "template-python-marker" and item["name"] == "render_summary"
        for item in pkg.lost
    )


@pytest.mark.skipif(_find_kimun_bin() is None, reason="kimun launcher not installed on PATH or ~/.local/bin/kimun")
def test_resident_client_loads_compiled_pydantic_package_in_shm(tmp_path: Path) -> None:
    # Keep resident workspace inside /dev/shm when free space allows, cleaning up in finally.
    shm_root = Path("/dev/shm")
    use_shm = shm_root.is_dir() and shutil.disk_usage(shm_root).free > 512 * 1024 * 1024
    base = shm_root if use_shm else Path("/tmp")
    proj = base / f"sldb-kimun-bridge-{os.getpid()}"
    rdir = base / f"skr-{os.getpid()}"
    shutil.rmtree(proj, ignore_errors=True)
    shutil.rmtree(rdir, ignore_errors=True)

    pkg = compile_models_to_package([WorkItemDoc, SpecTaskDoc], pkg_id="eval/domain", context="eval.domain")
    write_compiled_package(pkg, proj / "kimun" / "packages" / "eval" / "domain")
    (proj / "kimun" / "model.clj").write_text(
        "(ns eval.model (:require [eval.domain :as ed]))\n"
        "(ed/id item-one \"w-1\")\n"
        "(ed/title item-one \"Compiled synthetic work item\")\n",
        encoding="utf-8",
    )
    (proj / "docs").mkdir(parents=True, exist_ok=True)
    (proj / "docs" / "summary.md").write_text(
        "# Work Item\n\n## Summary\n\nCompiled synthetic specification overview.\n",
        encoding="utf-8",
    )

    client = KimunResidentClient(
        proj,
        kimun_bin=_find_kimun_bin(),
        env={"KIMUN_RESIDENT_DIR": str(rdir)},
    )
    try:
        pkg_res = client.pkg_check()
        assert pkg_res["ok"] is True
        assert "eval/domain" in pkg_res["order"]

        decl_res = client.declare_read()
        assert decl_res["summary"]["propositions"] >= 2

        rdf_count = client.eval_expr('(count (q {:r "vocab.rdf/type"}))', memory=True, read_only=True)
        assert rdf_count >= 2

        sec_hits = client.eval_expr('(sections-find "Summary")', memory=True, read_only=True)
        assert len(sec_hits) >= 1 and sec_hits[0]["path"] == "docs/summary.md"

        rank_hits = client.eval_expr('(corpus-rank "synthetic")', memory=True, read_only=True)
        assert len(rank_hits) >= 1 and rank_hits[0]["path"] == "docs/summary.md"

        assert client.ping() is not None
    finally:
        client.stop()
        shutil.rmtree(proj, ignore_errors=True)
        shutil.rmtree(rdir, ignore_errors=True)


def _temp_base(tmp_path: Path) -> Path:
    shm_root = Path("/dev/shm")
    if shm_root.is_dir() and shutil.disk_usage(shm_root).free > 512 * 1024 * 1024:
        return shm_root
    return Path("/tmp") if Path("/tmp").is_dir() else tmp_path


@pytest.mark.skipif(_find_kimun_bin() is None, reason="kimun launcher not installed on PATH or ~/.local/bin/kimun")
def test_sldb_builtin_models_package_and_workspace_bridge(tmp_path: Path) -> None:
    sldb_root = Path(__file__).resolve().parents[2]
    deskops_root = sldb_root.parent / "deskops"
    ir_root = sldb_root.parent / "specir"

    # Compile script output matches committed sldb/models package deterministically.
    import sys

    sys.path.insert(0, str(sldb_root / "tools"))
    from compile_kimun_packages import compile_sldb_models_onto, discover_sldb_builtin_models

    models = discover_sldb_builtin_models()
    assert len(models) == 15
    pkg = compile_sldb_models_onto()
    onto_dir = sldb_root / "kimun" / "packages" / "sldb" / "models"
    assert (onto_dir / "pkg.edn").read_text(encoding="utf-8") == pkg.pkg_edn
    assert (onto_dir / "src" / "sldb" / "models.clj").read_text(encoding="utf-8") == pkg.clojure_text

    search_roots = [r for r in (sldb_root, deskops_root, ir_root) if (r / "kimun" / "packages").is_dir()]
    discovered = discover_workspace_packages(search_roots)
    expected_ids = {"sldb/models", "deskops/onto", "deskops/readers", "specir/onto", "specir/views"}
    assert expected_ids <= {e.id for e in discovered}

    base = _temp_base(tmp_path)
    proj = base / f"sldb-ws-bridge-{os.getpid()}"
    rdir = base / f"swr-{os.getpid()}"
    shutil.rmtree(proj, ignore_errors=True)
    shutil.rmtree(rdir, ignore_errors=True)

    selected = [e for e in discovered if e.id in expected_ids]
    write_kimun_lock(proj, selected)
    (proj / "kimun").mkdir(parents=True, exist_ok=True)
    (proj / "desk" / "tasks").mkdir(parents=True, exist_ok=True)
    (proj / "docs").mkdir(parents=True, exist_ok=True)

    (proj / "kimun" / "workspace.clj").write_text(
        "(ns ws.main (:require [sldb.models :as sm] [deskops.onto :as d] [specir.onto :as sp] [vocab.rdf :as rdf]))\n"
        "(relation tracked-spec \"Task A tracks SLDB SpecDoc B.\" {:kind :object})\n"
        "(rdf/type task-ws deskops.onto/TaskDoc)\n"
        "(rdf/type spec-ws sldb.models/SpecDoc)\n"
        "(rdf/type cap-ws specir.onto/CapabilityDoc)\n"
        "(tracked-spec task-ws spec-ws)\n"
        "(sp/accepted-by cap-ws task-ws)\n",
        encoding="utf-8",
    )
    (proj / "desk" / "tasks" / "task-ws.md").write_text(
        "---\nid: task-ws\nstatus: active\n---\n# Workspace Bridge Task\n\n## Overview\n\nUnified bridge smoke doc.\n",
        encoding="utf-8",
    )

    with KimunWorkspaceBridge(
        proj,
        kimun_bin=_find_kimun_bin(),
        env={"KIMUN_RESIDENT_DIR": str(rdir)},
    ) as bridge:
        try:
            chk = bridge.pkg_check()
            assert chk["ok"] is True
            assert chk["by-origin"] == {"bundled": 21, "project": 0, "locked": 5}
            assert chk["findings"] == []

            rd = bridge.declare_read()
            assert rd["summary"]["reading-errors"] == 0
            assert {"sldb.models", "deskops.onto", "deskops.readers", "specir.onto", "specir.views", "ws.main"} <= {
                f["context"] for f in rd["files"]
            }

            sm = bridge.summary()
            assert sm["relations"] >= 600
            assert sm["propositions"] >= 5000

            vd = bridge.view_data(
                '{:query "[:find ?task ?status ?spec ?cap :where '
                '[?p1 :prop/r \\"ws.main/tracked-spec\\"] [?p1 :prop/a ?t] [?t :term/name ?task] [?p1 :prop/b ?s] [?s :term/name ?spec] '
                '[?p2 :prop/r \\"deskops.readers/has-status\\"] [?p2 :prop/a ?t] [?p2 :prop/b ?st] [?st :term/name ?status] '
                '[?p3 :prop/r \\"specir.onto/accepted-by\\"] [?p3 :prop/a ?c] [?c :term/name ?cap] [?p3 :prop/b ?t]]"}'
            )
            assert vd["rows"] == [["task-ws", "active", "spec-ws", "cap-ws"]]

            hits = bridge.sections_find("Overview")
            assert any(h["path"] == "desk/tasks/task-ws.md" for h in hits)
            ranked = bridge.corpus_rank("Unified", limit=5)
            assert any(h["path"] == "desk/tasks/task-ws.md" for h in ranked)
        finally:
            bridge.stop()
            shutil.rmtree(proj, ignore_errors=True)
            shutil.rmtree(rdir, ignore_errors=True)
