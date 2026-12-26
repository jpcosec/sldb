"""Tests for Layer -1 `kimun_resident` port and Layer 0 `kimun_compiler` (Pydantic -> Ring 1)."""

from __future__ import annotations

import hashlib
import os
import re
import shutil
from pathlib import Path
from typing import Annotated, ClassVar, Literal, Optional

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
from fixtures.kernel_eval.models import SpecTaskDoc, WorkItemDoc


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


def test_compiled_relation_kind_follows_the_field_shape() -> None:
    class TargetDoc(StructuredNLDoc):
        __template__: ClassVar[str] = "# ⸢rev•title⸥\n"
        title: str = Field(description="Title.")

    class LinkingDoc(StructuredNLDoc):
        __template__: ClassVar[str] = "# ⸢rev•title⸥\n"
        __references__: ClassVar[list[str]] = ["target", "shared"]
        title: str = Field(description="Title.")
        target: str = Field(description="Referenced TargetDoc id.")
        shared: str = Field(description="Shared name.")
        count: int = Field(description="A number.")
        notes: list[str] = Field(default_factory=list, description="Free text.")
        nested: list[TargetDoc] = Field(default_factory=list, description="Nested models.")
        mixed: str = Field(description="Mixed name.")

    class OtherDoc(StructuredNLDoc):
        __template__: ClassVar[str] = "# ⸢rev•title⸥\n"
        title: str = Field(description="Title.")
        shared: str = Field(description="Shared name.")
        mixed: dict = Field(description="Mixed name.")

    pkg = compile_models_to_package(
        [TargetDoc, LinkingDoc, OtherDoc],
        pkg_id="eval/kinds",
        context="eval.kinds",
        extra_relations=[("extra", "A has B.", "datatype")],
    )
    kinds = dict(re.findall(r'^\(relation (\S+) ".*" \{:kind (:\w+)\}\)$', pkg.clojure_text, re.MULTILINE))

    assert kinds["target"] == ":object"
    assert kinds["title"] == kinds["count"] == kinds["notes"] == kinds["extra"] == ":datatype"
    assert kinds["nested"] == ":property"
    # Tipos distintos entre modelos: referencia/literal y datatype/sin datatype.
    assert kinds["shared"] == kinds["mixed"] == ":property"


def test_optional_annotated_and_literal_fields_get_their_datatype() -> None:
    class LooseDoc(StructuredNLDoc):
        __template__: ClassVar[str] = "# ⸢rev•title⸥\n"
        title: str | None = Field(description="Title.")
        old: Optional[int] = Field(description="Old style optional.")
        named: Annotated[str, "note"] | None = Field(description="Annotated inside a union.")
        state: Literal["draft", "done"] = Field(description="Closed text.")
        level: Literal[1, 2] | None = Field(description="Closed number.")
        odd: Literal["a", 1] = Field(description="Mixed closed values.")
        either: str | int = Field(description="Two types.")
        tags: list[str] | None = Field(description="Optional list.")

    text = compile_models_to_package([LooseDoc], pkg_id="eval/loose", context="eval.loose").clojure_text
    shapes = dict(re.findall(r"\{sh/path eval\.loose/(\S+) ([^}]*)\}", text))

    expected = {
        "title": "sh/maxCount 1 sh/datatype xsd/string",
        "old": "sh/maxCount 1 sh/datatype xsd/integer",
        "named": "sh/maxCount 1 sh/datatype xsd/string",
        "state": 'sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string sh/in ["done" "draft"]',
        "level": 'sh/maxCount 1 sh/in ["1" "2"]',
        "odd": 'sh/minCount 1 sh/maxCount 1 sh/in ["1" "a"]',
        "either": "sh/minCount 1 sh/maxCount 1",
        "tags": "sh/datatype xsd/string",
    }
    assert {name: shapes[name] for name in expected} == expected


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


def _write_ring3_package(root: Path, pkg_id: str, context: str, clj_text: str, *, requires_id: str, view_name: str) -> Path:
    """Escribe un paquete Ring 3 sintetico (pkg.edn + entrada .clj) bajo `<root>/kimun/packages/<pkg_id>`."""
    entry_rel = "src/" + "/".join(context.split(".")) + ".clj"
    sha = hashlib.sha256(clj_text.encode("utf-8")).hexdigest()
    prefix = pkg_id.split("/", 1)[0]
    pkg_edn = (
        f"{{:id {pkg_id}, :ring 3, :version \"0.1.0\", "
        f':requires {{{requires_id} "0.1.0", vocab/rdf "1.0.0", vocab/rdfs "1.0.0"}}, '
        f":provides {{:views [{prefix}/{view_name}]}}, "
        f':entry "{entry_rel}", :sha256 "{sha}"}}\n'
    )
    pkg_dir = root / "kimun" / "packages" / Path(*pkg_id.split("/"))
    entry_path = pkg_dir / entry_rel
    entry_path.parent.mkdir(parents=True, exist_ok=True)
    entry_path.write_text(clj_text, encoding="utf-8")
    (pkg_dir / "pkg.edn").write_text(pkg_edn, encoding="utf-8")
    return pkg_dir


def _synthetic_consumer_roots(base: Path) -> list[Path]:
    """Raices con paquetes kimun sinteticos de un consumidor inventado, con la forma Ring 1 + Ring 3 habitual.

    Cada consumidor aporta un paquete `onto` Ring 1 compilado desde modelos sinteticos
    mas un paquete Ring 3 (`readers` o `views`) escrito a mano. Nada sale del checkout.
    """

    class TaskLedgerDoc(StructuredNLDoc):
        __template__: ClassVar[str] = "---\nid: ⸢rev•id⸥\nstatus: ⸢rev•status⸥\n---\n# ⸢rev•title⸥\n"
        __references__: ClassVar[list[str]] = ["depends_on"]
        __semantics__: ClassVar[dict[str, list[str]]] = {"type": ["synthetic", "task"]}

        id: str = Field(description="Synthetic task identifier.")
        title: str = Field(description="Synthetic task title.")
        status: str = Field(default="open", description="Lifecycle state of the synthetic task.")
        depends_on: list[str] = Field(default_factory=list, description="Synthetic task ids this task depends on.")

    class FeatureDoc(StructuredNLDoc):
        __template__: ClassVar[str] = "---\nid: ⸢rev•id⸥\naccepted_by: ⸢rev•accepted_by⸥\n---\n# ⸢rev•title⸥\n"
        __references__: ClassVar[list[str]] = ["accepted_by"]
        __semantics__: ClassVar[dict[str, list[str]]] = {"type": ["synthetic", "feature"]}

        id: str = Field(description="Synthetic feature identifier.")
        title: str = Field(description="Synthetic feature title.")
        accepted_by: str = Field(description="Synthetic task that accredits this feature.")

    bitacora_root = base / "bitacora"
    write_compiled_package(
        compile_models_to_package([TaskLedgerDoc], pkg_id="bitacora/onto", context="bitacora.onto"),
        bitacora_root / "kimun" / "packages" / "bitacora" / "onto",
    )
    _write_ring3_package(
        bitacora_root,
        "bitacora/readers",
        "bitacora.readers",
        '(ns bitacora.readers\n'
        '  "Synthetic Ring 3 readers over `bitacora.onto`: extracts task status from Markdown frontmatter."\n'
        '  {:iri "urn:kimun:pkg:bitacora:readers:" :how :declared :by "sldb-tests"}\n'
        '  (:require [bitacora.onto :as onto]\n'
        '            [vocab.rdf :as rdf]))\n\n'
        '(relation has-status "A esta en el estado B.")\n\n'
        '(def-view tasks\n'
        '  "Synthetic task status view."\n'
        '  {:hierarchy "bitacora.onto"})\n\n'
        '(reading (files "desk/tasks/*.md")\n'
        '  (fn [doc]\n'
        '    (when-let [f (:front doc)]\n'
        '      (when (seq (get f "status"))\n'
        '        (has-status (symbol (get f "id")) (symbol (get f "status")))))))\n',
        requires_id="bitacora/onto",
        view_name="tasks",
    )

    cartografia_root = base / "cartografia"
    write_compiled_package(
        compile_models_to_package([FeatureDoc], pkg_id="cartografia/onto", context="cartografia.onto"),
        cartografia_root / "kimun" / "packages" / "cartografia" / "onto",
    )
    _write_ring3_package(
        cartografia_root,
        "cartografia/views",
        "cartografia.views",
        '(ns cartografia.views\n'
        '  "Synthetic Ring 3 views over `cartografia.onto`."\n'
        '  {:iri "urn:kimun:pkg:cartografia:views:" :how :declared :by "sldb-tests"}\n'
        '  (:require [cartografia.onto :as onto]\n'
        '            [vocab.rdf :as rdf]))\n\n'
        '(def-view features\n'
        '  "Synthetic features and the tasks that accredit them."\n'
        '  {:query "[:find ?f ?t :where [?p :prop/r \\"cartografia.onto/accepted-by\\"] [?p :prop/a ?f] [?p :prop/b ?t]]"})\n',
        requires_id="cartografia/onto",
        view_name="features",
    )
    return [bitacora_root, cartografia_root]


def _temp_base(tmp_path: Path) -> Path:
    shm_root = Path("/dev/shm")
    if shm_root.is_dir() and shutil.disk_usage(shm_root).free > 512 * 1024 * 1024:
        return shm_root
    return Path("/tmp") if Path("/tmp").is_dir() else tmp_path


@pytest.mark.skipif(_find_kimun_bin() is None, reason="kimun launcher not installed on PATH or ~/.local/bin/kimun")
def test_sldb_builtin_models_package_and_workspace_bridge(tmp_path: Path) -> None:
    sldb_root = Path(__file__).resolve().parents[4]
    consumer_roots = _synthetic_consumer_roots(tmp_path / "consumers")

    # Compile script output matches committed sldb/models package deterministically.
    import sys

    sys.path.insert(0, str(sldb_root / "tools"))
    from compile_kimun_packages import compile_sldb_models_onto, discover_sldb_builtin_models

    models = discover_sldb_builtin_models()
    assert len(models) == 18  # + EvidenceDoc, SubscriptionDoc (already on main), AnnotationDoc
    pkg = compile_sldb_models_onto()
    onto_dir = sldb_root / "kimun" / "packages" / "sldb" / "models"
    assert (onto_dir / "pkg.edn").read_text(encoding="utf-8") == pkg.pkg_edn
    assert (onto_dir / "src" / "sldb" / "models.clj").read_text(encoding="utf-8") == pkg.clojure_text

    search_roots = [r for r in (sldb_root, *consumer_roots) if (r / "kimun" / "packages").is_dir()]
    discovered = discover_workspace_packages(search_roots)
    expected_ids = {"sldb/models", "bitacora/onto", "bitacora/readers", "cartografia/onto", "cartografia/views"}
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
        "(ns ws.main (:require [sldb.models :as sm] [bitacora.onto :as b] [cartografia.onto :as c] [vocab.rdf :as rdf]))\n"
        "(relation tracked-spec \"Task A tracks SLDB SpecDoc B.\" {:kind :object})\n"
        "(rdf/type task-ws bitacora.onto/TaskLedgerDoc)\n"
        "(rdf/type spec-ws sldb.models/SpecDoc)\n"
        "(rdf/type cap-ws cartografia.onto/FeatureDoc)\n"
        "(tracked-spec task-ws spec-ws)\n"
        "(c/accepted-by cap-ws task-ws)\n",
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
            assert {"sldb.models", "bitacora.onto", "bitacora.readers", "cartografia.onto", "cartografia.views", "ws.main"} <= {
                f["context"] for f in rd["files"]
            }

            sm = bridge.summary()
            assert sm["relations"] >= 100
            assert sm["propositions"] >= 500

            vd = bridge.view_data(
                '{:query "[:find ?task ?status ?spec ?cap :where '
                '[?p1 :prop/r \\"ws.main/tracked-spec\\"] [?p1 :prop/a ?t] [?t :term/name ?task] [?p1 :prop/b ?s] [?s :term/name ?spec] '
                '[?p2 :prop/r \\"bitacora.readers/has-status\\"] [?p2 :prop/a ?t] [?p2 :prop/b ?st] [?st :term/name ?status] '
                '[?p3 :prop/r \\"cartografia.onto/accepted-by\\"] [?p3 :prop/a ?c] [?c :term/name ?cap] [?p3 :prop/b ?t]]"}'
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
