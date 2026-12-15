"""Tests for `OxigraphBackend`, RDF projection, SPARQL 1.1 compilation and `sldb graph sparql|export-rdf`."""

from __future__ import annotations

import io
import json
import sys
from contextlib import redirect_stdout
from pathlib import Path

import pytest

import sldb.api as api

pytest.importorskip("pyoxigraph", reason="the `rdf` extra (pyoxigraph) is not installed")

from sldb.cli import main as cli_main
from sldb.edges.graph import graph_export_rdf, graph_sparql
from sldb.store.edge_index.edge_index import EdgeIndex
from sldb.store.edge_index.node_ids import doc_node_id, model_node_id, tag_node_id
from sldb.store.edge_index.unresolved_reference import UnresolvedReference
from sldb.store.graph.backend import NetworkXBackend, OxigraphBackend
from sldb.store.graph.backend.rdf_iris import DEFAULT_PREFIXES
from sldb.store.models import EdgeNodeRecord, EdgeRecord
from test_api_graph_analysis import MODELS as ANALYSIS_MODELS, MODULE as ANALYSIS_MODULE, AnalysisWorld


def _doc_node(export_id: str, payload: dict, *, name: str | None = None) -> EdgeNodeRecord:
    model, doc_name = export_id.split(":", 1)
    return EdgeNodeRecord(
        id=doc_node_id(export_id),
        node_type=model,
        semantics={"name": name or doc_name, "model": model, "path": f"docs/{doc_name}.md"},
        payload=payload,
    )


def _model_node(name: str, base_models: list[str] = (), tags: list[str] = ()) -> EdgeNodeRecord:
    return EdgeNodeRecord(
        id=model_node_id(name),
        node_type="sldb_model",
        semantics={"base_models": list(base_models), "semantic_tags": list(tags)},
    )


def _tag_node(tag: str) -> EdgeNodeRecord:
    return EdgeNodeRecord(id=tag_node_id(tag), node_type="semantic_tag", semantics={"tag": tag})


def _edge(src: str, rel: str, tgt: str, field: str | None = None) -> EdgeRecord:
    meta = {"field": field} if field else {}
    return EdgeRecord(source=doc_node_id(src), target=doc_node_id(tgt), relation=rel, metadata=meta)


def _rich_index() -> EdgeIndex:
    nodes: dict[str, EdgeNodeRecord] = {
        model_node_id("TaskDoc"): _model_node("TaskDoc", [], ["work.base"]),
        model_node_id("TaskCodeDoc"): _model_node("TaskCodeDoc", ["TaskDoc"], ["work.code"]),
        model_node_id("ReviewDoc"): _model_node("ReviewDoc", [], ["quality.review"]),
        model_node_id("AtomDoc"): _model_node("AtomDoc", [], ["knowledge.atom"]),
        model_node_id("AtomAdrDoc"): _model_node("AtomAdrDoc", ["AtomDoc"], []),
        model_node_id("PolicyDoc"): _model_node("PolicyDoc"),
        model_node_id("DomainOpDoc"): _model_node("DomainOpDoc"),
        model_node_id("InterfaceControlDoc"): _model_node("InterfaceControlDoc"),
        model_node_id("RelationDoc"): _model_node("RelationDoc"),
        tag_node_id("work"): _tag_node("work"),
        tag_node_id("work.base"): _tag_node("work.base"),
        tag_node_id("work.code"): _tag_node("work.code"),
        tag_node_id("work.alias"): _tag_node("work.alias"),
        doc_node_id("TaskCodeDoc:t1"): _doc_node("TaskCodeDoc:t1", {"title": "uno", "status": "closed", "priority": 1, "tags": ["a"], "pills": []}),
        doc_node_id("TaskCodeDoc:t2"): _doc_node(
            "TaskCodeDoc:t2",
            {"title": "dos", "status": "open", "current_node": "ritual-execution", "priority": 3, "tags": [], "pills": ["p1"], "depends_on": ["TaskCodeDoc:t1"]},
        ),
        doc_node_id("TaskCodeDoc:t3"): _doc_node(
            "TaskCodeDoc:t3",
            {"title": "tres", "status": "open", "current_node": "ritual-execution", "priority": 5, "depends_on": ["TaskCodeDoc:t2", "TaskCodeDoc:ghost"]},
        ),
        doc_node_id("ReviewDoc:r1"): _doc_node(
            "ReviewDoc:r1",
            {"subject": "TaskCodeDoc:t1", "subject__anchor_state": "intact", "verdict": "accepted", "kind": "preflight"},
        ),
        doc_node_id("ReviewDoc:r2"): _doc_node(
            "ReviewDoc:r2",
            {"subject": "TaskCodeDoc:t1", "subject__anchor_state": "intact", "verdict": "accepted", "kind": "bundle"},
        ),
        doc_node_id("ReviewDoc:r3"): _doc_node(
            "ReviewDoc:r3",
            {"subject": "TaskCodeDoc:t2", "subject__anchor_state": "changed", "verdict": "accepted", "kind": "preflight"},
        ),
        doc_node_id("AtomAdrDoc:adr1"): _doc_node("AtomAdrDoc:adr1", {"status": "accepted"}),
        doc_node_id("AtomAdrDoc:adr2"): _doc_node("AtomAdrDoc:adr2", {"status": "accepted", "supersedes": ["AtomAdrDoc:adr1"]}),
        doc_node_id("PolicyDoc:pol1"): _doc_node("PolicyDoc:pol1", {"title": "p1"}),
        doc_node_id("DomainOpDoc:op1"): _doc_node("DomainOpDoc:op1", {"title": "op1"}),
        doc_node_id("InterfaceControlDoc:ctrl1"): _doc_node("InterfaceControlDoc:ctrl1", {"title": "ctrl1"}),
        doc_node_id("RelationDoc:rel1"): _doc_node(
            "RelationDoc:rel1",
            {"relation_type": "invokes", "attributes": {"origen": "observado", "verificacion": "verificado"}},
        ),
        doc_node_id("RelationDoc:rel2"): _doc_node(
            "RelationDoc:rel2",
            {"relation_type": "invokes", "attributes": {"origen": "observado", "verificacion": "invalido"}},
        ),
    }
    edges = [
        _edge("TaskCodeDoc:t2", "references", "TaskCodeDoc:t1", "depends_on"),
        _edge("TaskCodeDoc:t3", "references", "TaskCodeDoc:t2", "depends_on"),
        _edge("TaskCodeDoc:t1", "references", "TaskCodeDoc:t3", "depends_on"),  # ciclo
        _edge("TaskCodeDoc:t1", "references", "AtomAdrDoc:adr1", "references"),
        _edge("ReviewDoc:r1", "references", "TaskCodeDoc:t1", "subject"),
        _edge("ReviewDoc:r2", "references", "TaskCodeDoc:t1", "subject"),
        _edge("ReviewDoc:r3", "references", "TaskCodeDoc:t2", "subject"),
        _edge("AtomAdrDoc:adr2", "references", "AtomAdrDoc:adr1", "supersedes"),
        _edge("DomainOpDoc:op1", "governed_by", "PolicyDoc:pol1"),
        _edge("InterfaceControlDoc:ctrl1", "triggers", "DomainOpDoc:op1"),
        EdgeRecord(source=tag_node_id("work.base"), target=tag_node_id("work"), relation="semantic_parent"),
        EdgeRecord(source=tag_node_id("work.code"), target=tag_node_id("work.base"), relation="semantic_parent"),
        EdgeRecord(source=tag_node_id("work"), target=tag_node_id("work.alias"), relation="semantic_equivalent"),
    ]
    unresolved = [
        UnresolvedReference(
            source="TaskCodeDoc:t3",
            model="TaskCodeDoc",
            field="depends_on",
            target="TaskCodeDoc:ghost",
            target_export_id="TaskCodeDoc:ghost",
            relation="references",
            reason="missing_document",
        )
    ]
    return EdgeIndex(nodes=nodes, edges=edges, unresolved_references=unresolved)


def test_oxigraph_analyze_matches_networkx(tmp_path: Path):
    sys.modules.pop(ANALYSIS_MODULE, None)
    (tmp_path / f"{ANALYSIS_MODULE}.py").write_text(ANALYSIS_MODELS, encoding="utf-8")
    world = AnalysisWorld(tmp_path)
    idx = api.load_edge_index(world.store, include_linked=False)

    nx_be = NetworkXBackend()
    ox_be = OxigraphBackend()
    nx_be.load(idx, None)
    ox_be.load(idx, None)

    for op, kwargs in (
        ("path", {"source": "sldb://document/Spec:s3", "target": "sldb://document/Spec:s1", "relations": None, "directed": False}),
        ("cycles", {"relations": None, "limit": 10}),
        ("order", {"relations": None}),
        ("components", {"relations": None, "node_types": None}),
        ("central", {"kind": "degree", "relations": None, "node_types": None, "limit": 5}),
        ("similar", {"node_id": "sldb://document/Spec:s1", "relations": ("tagged_as",), "limit": 5, "node_types": None}),
    ):
        assert ox_be.analyze(op, **kwargs) == nx_be.analyze(op, **kwargs), op


@pytest.mark.parametrize(
    "predicate",
    [
        "model <= TaskDoc",
        'model_tag("work")',
        'model_tag("work.alias")',
        'model_tag("work.code")',
        "has(tags)",
        "nonempty(tags)",
        "has(status) and priority >= 3",
        'status != "open"',
        'title ~ "^d"',
        'doc ~ "^t[12]$"',
        'status in ["open", "closed"]',
        'any(depends_on: status = "closed")',
        'all(depends_on: status = "closed")',
        'none(depends_on+: status = "missing")',
        "count(depends_on+: has(status)) >= 2",
        "count(depends_on: has(status)) = 0",
        'any(^subject: anchor_state = "intact" and verdict = "accepted")',
        "any(depends_on.references: model <= AtomDoc)",
        "any(^rel:governed_by: any(^rel:triggers: model <= InterfaceControlDoc))",
    ],
)
def test_sparql_compiler_parity_with_networkx_eval(predicate: str):
    idx = _rich_index()
    nx_be, ox_be = NetworkXBackend(), OxigraphBackend()
    nx_be.load(idx, None)
    ox_be.load(idx, None)

    expected = {f["node"] for f in nx_be.eval(predicate) if f["holds"] == "true"}
    got = ox_be.eval_sparql(predicate)
    assert got is not None, f"expected SPARQL compilation for {predicate!r}"
    assert got == expected, predicate
    assert ox_be.eval(predicate) == nx_be.eval(predicate)


def test_compile_rule_real_rules():
    idx = _rich_index()
    ox_be = OxigraphBackend()
    ox_be.load(idx, None)

    assert ox_be.eval_rule_violations(
        "model <= TaskCodeDoc",
        'current_node = "ritual-execution"',
        'any(^subject: anchor_state = "intact" and verdict = "accepted" and kind = "preflight") '
        'and any(^subject: anchor_state = "intact" and verdict = "accepted" and kind = "bundle") '
        'and all(depends_on: status = "closed")',
    ) == {"TaskCodeDoc:t2", "TaskCodeDoc:t3"}

    assert ox_be.eval_rule_violations(
        "model <= TaskDoc",
        "",
        "not nonempty(pills) or any(references: model <= AtomDoc)",
    ) == {"TaskCodeDoc:t2"}

    assert ox_be.eval_rule_violations(
        "model <= AtomAdrDoc",
        'status = "accepted"',
        'none(^supersedes: status = "accepted")',
    ) == {"AtomAdrDoc:adr1"}

    assert ox_be.eval_rule_violations(
        "model <= RelationDoc",
        'relation_type in ["invokes", "triggers"]',
        'attributes.origen in ["observado", "declarado"] and attributes.verificacion in ["sin_verificar", "verificado"]',
    ) == {"RelationDoc:rel2"}


def test_eval_fallbacks_and_projection_error():
    idx = _rich_index()
    ox_be = OxigraphBackend()
    ox_be.load(idx, None)

    assert ox_be.eval_sparql("priority >= {min_prio}") is None
    assert ox_be.eval_sparql('"a" in tags') is None
    assert ox_be.eval('any(depends_on: status = "open")', {"id": "Task:a"})[0]["holds"] == "false"

    with pytest.raises(ValueError, match="sin proyección para TaskCodeDoc:t1"):
        ox_be.eval("has(status)", "TaskCodeDoc:t1")


def test_incremental_update_and_remove_document():
    idx = _rich_index()
    ox_be = OxigraphBackend()
    ox_be.load(idx, None)

    assert "TaskCodeDoc:t1" in (ox_be.eval_sparql('status = "closed"') or set())
    ox_be.update_document(
        "TaskCodeDoc:t1",
        idx.node("TaskCodeDoc:t1"),
        {"title": "uno", "status": "open", "priority": 1},
        [],
    )
    assert "TaskCodeDoc:t1" not in (ox_be.eval_sparql('status = "closed"') or set())
    assert "TaskCodeDoc:t1" in (ox_be.eval_sparql('status = "open"') or set())

    ox_be.remove_document("TaskCodeDoc:t1")
    assert "TaskCodeDoc:t1" not in (ox_be.eval_sparql("model <= TaskCodeDoc") or set())


def test_sparql_forms_limits_readonly_and_rdf_export(tmp_path: Path):
    sys.modules.pop(ANALYSIS_MODULE, None)
    (tmp_path / f"{ANALYSIS_MODULE}.py").write_text(ANALYSIS_MODELS, encoding="utf-8")
    world = AnalysisWorld(tmp_path)

    sel = graph_sparql(world.store, DEFAULT_PREFIXES + "SELECT ?d WHERE { ?d s:docName ?n } ORDER BY ?n", limit=2)
    assert sel["form"] == "select" and len(sel["rows"]) == 2 and sel["truncated"] is True

    ask = graph_sparql(world.store, DEFAULT_PREFIXES + "ASK { ?d s:docName ?n }")
    assert ask == {"form": "ask", "boolean": True}

    con = graph_sparql(world.store, DEFAULT_PREFIXES + "CONSTRUCT { ?d s:docName ?n } WHERE { ?d s:docName ?n }")
    assert con["form"] == "construct" and "docName" in con["triples"]

    with pytest.raises(ValueError, match="read-only"):
        graph_sparql(world.store, "DROP ALL")

    for fmt in ("trig", "nquads", "turtle", "nt"):
        exported = graph_export_rdf(world.store, fmt=fmt)
        assert "docName" in exported, fmt


def test_store_with_oxigraph_backend_e2e_rules_and_cli(tmp_path: Path):
    mod_name = "sldb_oxigraph_e2e_models"
    sys.modules.pop(mod_name, None)
    (tmp_path / f"{mod_name}.py").write_text(
        "from pydantic import Field\nfrom sldb.models.structured_doc import StructuredNLDoc\n\n"
        "class TaskItem(StructuredNLDoc):\n"
        "    __references__ = ['depends_on']\n"
        "    __template__ = '---\\nstatus: ⸢rev•status⸥\\ndepends_on: ⸢rev•depends_on⸥\\n---\\n\\n# ⸢rev•title⸥'\n"
        "    title: str = Field(description='Title.')\n"
        "    status: str = Field(default='open', description='Status.')\n"
        "    depends_on: str = Field(default='', description='Dep.')\n",
        encoding="utf-8",
    )
    sys.path.insert(0, str(tmp_path))
    try:
        root = tmp_path / "repo"
        root.mkdir()
        store = api.init_store(root).store_path
        decl = api.StoreDeclaration.model_validate({"version": 1, "graph_backend": "oxigraph"})
        from sldb.stores.store_declaration import save_declaration

        save_declaration(store, decl)
        api.add_model(store, f"{mod_name}:TaskItem")
        api.add_model(store, "sldb.models.rule_doc:RuleDoc")
        api.create_document(store, "TaskItem", "t1", {"title": "T1", "status": "open"})
        api.create_document(
            store,
            "RuleDoc",
            "must-close",
            {"title": "must-close", "subject": "model <= TaskItem", "condition": 'status = "closed"', "severity": "error", "moment": "on_check"},
        )
        findings = api.rules_check(store)
        assert len(findings) == 1 and findings[0].subject == "TaskItem:t1"
        explained = api.rules_explain(store, "RuleDoc:must-close", "TaskItem:t1")
        assert explained["finding"]["holds"] == "false"

        out = io.StringIO()
        with redirect_stdout(out):
            code = cli_main(["graph", "sparql", DEFAULT_PREFIXES + "SELECT ?n WHERE { ?d s:docName ?n } ORDER BY ?n", "--store", str(store)])
        assert code == 0
        parsed = json.loads(out.getvalue())
        assert [r["n"] for r in parsed["rows"]] == ["must-close", "t1"]

        out_rdf = io.StringIO()
        with redirect_stdout(out_rdf):
            code_rdf = cli_main(["graph", "export-rdf", "--format", "turtle", "--store", str(store)])
        assert code_rdf == 0 and "TaskItem" in out_rdf.getvalue()
    finally:
        sys.path.remove(str(tmp_path))
