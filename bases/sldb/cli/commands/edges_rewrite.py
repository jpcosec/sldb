"""`sldb edges referrers TARGET`, `sldb edges rewrite TARGET --to NEW | --remove [--dry-run]` `sldb edges take DOC` and
`sldb edges states-check --since REV`: CLI adapters over `sldb.api.referrers`, `sldb.api.rewrite_references` (GD22)
`sldb.api.take_transition` and `sldb.api.state_history_check`.

With `--format json` the first prints the list of `Referrer` and the second the `RewriteReport`,
exactly the bodies `GET /edges/referrers` and `POST /edges/rewrite` answer; `--envelope` wraps
them in `data`. `--to` and `--remove` exclude each other and one is required (argparse: exit 2,
`cli/usage` in the envelope). A target that is unknown or ambiguous, or a payload the model
refuses, leaves every document as it was and exits through the envelope's typed error.
"""

from __future__ import annotations

from typing import Any

from sldb.edges.referrers import referrers
from sldb.edges.rewrite_references import rewrite_references
from sldb.cli.output_format import emit


def edges_referrers(args: Any) -> int:
    """Print every reference to `args.target`; 0 always."""
    found = [referrer.to_dict() for referrer in referrers(args.store, args.target, args.pythonpath)]
    emit(found, args.format, "\n".join(_referrer_line(item) for item in found) or f"No references to {args.target}")
    return 0


def edges_rewrite(args: Any) -> int:
    """Rewrite or remove every reference to `args.target` (or report it with `--dry-run`); 0 always."""
    report = rewrite_references(args.store, args.target, args.to, dry_run=args.dry_run, pythonpath=args.pythonpath).to_dict()
    lines = [_change_line(item) for item in report["changed"]] + [f"skipped {item['source']} ({item['location']}): {item['reason']}" for item in report["skipped"]]
    summary = f"{'would change' if args.dry_run else 'changed'} {len(report['changed'])} reference(s), skipped {len(report['skipped'])}"
    emit(report, args.format, "\n".join([*lines, summary]))
    return 0


def edges_canonicalize(args: Any) -> int:
    """Rewrite (with `--apply`) or report the old-spelled RelationDoc ends; 0 always."""
    from sldb.edges.canonical_ends import canonicalize_relation_ends

    report = canonicalize_relation_ends(args.store, apply=args.apply, pythonpath=args.pythonpath).model_dump()
    lines = [f"{item['document']} .{item['field']}: {item['before']!r} -> {item['after']!r}" for item in report["changed"]]
    summary = f"{'changed' if report['applied'] else 'would change'} {len(report['changed'])} end(s)"
    emit(report, args.format, "\n".join([*lines, summary]))
    return 0


def _referrer_line(item: dict[str, Any]) -> str:
    where = f"{item['location']}" if item["origin"] == "mention" else f"{item['source']} .{item['field']}" + ("" if item["index"] is None else f"[{item['index']}]")
    return f"{item['origin']}: {where}"


def _change_line(item: dict[str, Any]) -> str:
    where = item["location"] if item["location"] else f"{item['source']} .{item['field']}" + ("" if item["index"] is None else f"[{item['index']}]")
    return f"{where}: {item['before']!r} -> {item['after']!r}"


def edges_take(args: Any) -> int:
    """Take a transition of `args.document` (`sldb.api.take_transition`); 0 when one was taken, 1 when none holds."""
    from sldb.edges.take_transition import take_transition

    report = take_transition(args.store, args.document, args.relation, args.note, args.pythonpath, dry_run=args.dry_run).model_dump()
    emit(report, args.format, _taken_text(report))
    return 0 if report["taken"] else 1


def _taken_text(report: dict[str, Any]) -> str:
    if report["taken"]:
        verb = "would take" if report["dry_run"] else "took"
        lines = [f"{report['document']}: {verb} {report['relation']} {report['source']} -> {report['target']}"]
    else:
        lines = [f"{report['document']}: no transition taken from {report['source']}"]
    lines += [f"  {f['level']}: [{f['code']}] {f['what']}" for f in report["findings"]]
    lines += [f"  waiting {w['relation']} -> {w['target']}: {w['condition'] or '(no condition)'}" for w in ([] if report["taken"] else report["waiting"])]
    return "\n".join(lines)


def edges_states_check(args: Any) -> int:
    """Check the state moves of `args.since..args.until` (`state_history_check`); 1 when one broke the machine."""
    from sldb.edges.state_history_check import state_history_check

    found = state_history_check(args.store, args.since, args.until, args.pythonpath)
    emit([f.as_dict() for f in found], args.format, "\n".join(f.line() for f in found) or f"PASS: every state moved in {args.since}..{args.until} by a transition")
    return 1 if found else 0
