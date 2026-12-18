"""CLI orchestration for code-derived reference documents."""
from __future__ import annotations

import json
from contextlib import redirect_stdout
from pathlib import Path
import sys
from sldb.cli.commands import selfdoc_python
from sldb.cli.selfdoc_prune import prune_orphans, prune_plans, split_lost
from sldb.cli.selfdoc_context import documentation_store, load_parser
from sldb.cli.selfdoc_inspect import inspect_documents
from sldb.cli.selfdoc_write import write_documents
from sldb.selfdoc.cli_tree import compare
from sldb.selfdoc.report_findings import CLI_TREE
from sldb.selfdoc.materialize import plan_documents
from sldb.selfdoc.parser import ParserScanner
from sldb.selfdoc.python_materialize import plan_python_documents
from sldb.selfdoc.python_scanner import PythonScanner
from sldb.store.resolver import find_local_store

_OWN_FACTORY = "sldb.cli.parser:build_parser"


class SelfdocCLI:
    """Scan parser facts, synchronize tracked documents, or check freshness."""

    def run(self, args) -> int:
        """Use JSON stdout; existing lifecycle messages go to stderr."""
        if args.selfdoc_command.startswith("python-"):
            return self._python_operate(args)
        if args.selfdoc_command == "scan":
            return self._scan(args)
        store, root = documentation_store(args.store)
        output = (root / args.output).resolve()
        if not output.is_relative_to(root):
            raise ValueError("Self-documentation output must stay within the store project")
        records = self._records(args, root)
        return self._operate(args, records, store, root, output)

    def _python_operate(self, args) -> int:
        store, root = documentation_store(args.store)
        sources = selfdoc_python.source_roots(args, root)
        if args.selfdoc_command == "python-scan":
            return selfdoc_python.scan_and_maybe_write_graph(args, store, root, sources[0])
        records = [r for source in sources for r in PythonScanner().scan(source, args.package)]
        report = self._sync_python_documents(args, root, records)
        return 0 if report.ok else 1

    def _sync_python_documents(self, args, root, records):
        store, _root = documentation_store(args.store); output = selfdoc_python.documentation_output(root, args.output)
        spec = selfdoc_python.architecture_spec_path(root, args.architecture_spec)
        graph, graph_output = selfdoc_python.python_graph(args, store, root); plans = plan_python_documents(records, args.system, output, spec)
        report = selfdoc_python.python_report(plans, graph, graph_output, store, root, output, args.system)
        if args.selfdoc_command == "python-sync" and not report.metadata_errors:
            report = self._write_python(args, report, (store, root, output), plans, graph, graph_output)
        _print_report(report); return report

    def _write_python(self, args, report, where, plans, graph, graph_output):
        """Write the documents and the graph, then report on what is on disk now (the plans made
        before writing still said `missing`, so a first sync always returned 1). What is on disk
        is each plan's own text, so the plans are brought forward, not made again (planning
        every symbol twice was a third of a sync)."""
        store, root, output = where
        plans, lost = split_lost(plans, report, root) if args.prune_lost else (plans, [])
        written = selfdoc_python.write_python_plans(plans, store, root)
        pruned = prune_plans(lost, store) + (prune_orphans(store, root, args.system, plans + lost) if args.prune_lost else [])
        selfdoc_python.write_python_graph(graph, graph_output)
        on_disk = [plan.model_copy(update={"previous": plan.markdown, "changed": False}) for plan in plans]
        report = selfdoc_python.python_report(on_disk, graph, graph_output, store, root, output, args.system)
        report.written, report.pruned = written, pruned
        return report

    def _records(self, args, root):
        return ParserScanner(args.include_hidden).scan(load_parser(args.factory, root, args.pythonpath))

    def _scan(self, args):
        local = find_local_store()
        root = documentation_store(args.store)[1] if args.store else (local.parent if local else Path.cwd())
        records = self._records(args, root)
        print(json.dumps({"factory": args.factory, "commands": [r.model_dump() for r in records]}, indent=2))
        return 0

    def _operate(self, args, records, store, root, output):
        plans = plan_documents(records, args.system, args.factory, output)
        report = inspect_documents(plans, store, root, output, args.system)
        if args.selfdoc_command == "sync":
            with redirect_stdout(sys.stderr):
                written = write_documents(plans, store, root)
            plans = plan_documents(records, args.system, args.factory, output)
            report = inspect_documents(plans, store, root, output, args.system)
            report.written = written
        return self._finish(args, root, report)

    def _finish(self, args, root, report) -> int:
        self._check_cli_tree(args, root, report)
        _print_report(report)
        return 0 if report.ok else 1

    def _check_cli_tree(self, args, root, report) -> None:
        """Compare sldb's own parser with its hand-written tree document (when the project has one)."""
        document = root / CLI_TREE
        if args.factory == _OWN_FACTORY and document.is_file():
            report.cli_tree_missing, report.cli_tree_stale = compare(load_parser(args.factory, root, args.pythonpath), document)

def _print_report(report) -> None:
    """The report as JSON, its alerts in it and by every other route (`sldb.cli.alert_sink`)."""
    from sldb.cli import alert_sink
    from sldb.selfdoc.report_findings import report_findings, report_payload

    print(json.dumps(report_payload(report), indent=2))
    alert_sink.report(report_findings(report), text=False)
