"""Tests for Layer -1 `kimun_resident` port and Layer 0 `kimun_compiler` (Pydantic -> Ring 1)."""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import ClassVar

import pytest
from pydantic import Field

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
