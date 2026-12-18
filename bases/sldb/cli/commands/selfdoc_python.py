"""Orchestration helpers for the python-* selfdoc commands."""
from __future__ import annotations

import json
from contextlib import redirect_stdout
from pathlib import Path
import sys
from sldb.cli.selfdoc_context import documentation_store
from sldb.cli.selfdoc_inspect import inspect_documents
from sldb.cli.selfdoc_write import write_documents
from sldb.selfdoc.source_graph_file import graph_state, write_source_graph
from sldb.selfdoc.python_relation_registry import (
    registered_source_relations,
    validate_source_snapshot,
)
from sldb.selfdoc.python_scanner import PythonScanner
from sldb.selfdoc.python_source_graph import source_snapshot
from sldb.selfdoc.python_purpose import purpose_conflict
from sldb.selfdoc.python_source_scan import docstring_survey, metadata_diagnostics, scan_source_facts

DEFAULT_GRAPH_OUTPUT = ".sldb_cache/graphs/python-source.graph.json"


def print_python_records(source, root, records) -> None:
    print(json.dumps({"source_root": str(source.relative_to(root)), "symbols": [item.model_dump() for item in records]}, indent=2))


def python_report(plans, graph, graph_output, store, root, output, system):
    report = inspect_documents(plans, store, root, output, system)
    state = graph_state(graph, graph_output)
    if state != "current":
        (report.graph_stale if state == "stale" else report.graph_errors).append(f"{graph_output.relative_to(root)}{'' if state == 'stale' else f' ({state})'}")
    report.metadata_errors = list(graph["metadata"].get("diagnostics", []))
    report.purpose_conflicts = [str(p.path.relative_to(root)) for p in plans if purpose_conflict(p.payload.purpose, p.payload.docstring)]
    _survey(report, graph["metadata"])
    return report


def _survey(report, metadata: dict) -> None:
    """What the source declares and resolves, apart from errors (informational)."""
    survey = metadata.get("survey", {})
    report.undeclared, report.unexplained = len(survey.get("undeclared", [])), list(survey.get("unexplained", []))
    report.unresolved_references = list(metadata.get("unresolved_references", []))


def scan_and_maybe_write_graph(args, store, root, source) -> int:
    """`python-scan`: print the records and, when `--graph-output` is given, write the graph
    (scan only: track nothing)."""
    records = PythonScanner().scan(source, args.package, include_modules=True)
    print_python_records(source, root, records)
    if getattr(args, "graph_output", None):
        graph, graph_output = python_graph(args, store, root, validate=False)
        write_python_graph(graph, graph_output)
    return 0


def python_graph(args, store, root, validate: bool = True):
    """The source graph for `--source-root` under `root` (the store's own project, so a sibling
    repo is scanned through its store). Without validation it is a plain scan artifact: nothing
    is tracked and the store's registered relation types are not required, so a fresh store
    can still emit its graph. sync/check keep the validated default."""
    output = _graph_output_path(args, root)
    sources = source_roots(args, root)
    files = [fact for source in sources for fact in scan_source_facts(source, args.package)]
    graph = source_snapshot(files, getattr(args, "system", None) or "sldb")
    _fill_graph_metadata(graph, sources, files)
    if validate:
        validate_source_snapshot(graph, registered_source_relations(store, root))
    return graph, output


def _graph_output_path(args, root):
    output = (root / (getattr(args, "graph_output", None) or DEFAULT_GRAPH_OUTPUT)).resolve()
    if not output.is_relative_to(root):
        raise ValueError("The source graph must stay within the store project")
    return output


def _fill_graph_metadata(graph, sources, files) -> None:
    graph["metadata"]["diagnostics"] = [d for source in sources for d in metadata_diagnostics(source, files)]
    surveys = [docstring_survey(source) for source in sources]
    graph["metadata"]["survey"] = {kind: [x for s in surveys for x in s[kind]] for kind in ("undeclared", "unexplained")}


def source_roots(args, root) -> list:
    """Every `--source-root` under `root` (repeatable; `src` when none is given)."""
    names = [args.source_root] if isinstance(args.source_root, str) else (args.source_root or ["src"])
    roots = [(root / name).resolve() for name in names]
    if any(not source.is_relative_to(root) for source in roots):
        raise ValueError("Python source root must stay within the store project")
    return roots


def write_python_graph(graph, output) -> None:
    write_source_graph(graph, output)


def documentation_output(root, output_arg):
    output = (root / output_arg).resolve()
    if not output.is_relative_to(root):
        raise ValueError("Self-documentation output must stay within the store project")
    return output


def write_python_plans(plans, store, root):
    """Write the plans and return how many documents were written. (The caller re-plans and
    reports on what is on disk now; re-planning and inspecting here too — only for the count —
    materialized every symbol twice per sync.)"""
    with redirect_stdout(sys.stderr):
        return write_documents(plans, store, root)


def architecture_spec_path(root, value):
    return (root / value).resolve() if value else None