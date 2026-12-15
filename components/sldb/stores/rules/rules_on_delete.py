"""`on_delete` (rules.md §9.7, pedido C4 de deskops): the rules a document must pass before it
stops being tracked.

A step of `untrack_document` (and so of `delete_document`), before anything is touched: each
`on_delete` rule that applies to the document is evaluated on it as the index has it, with
every edge still in place, so a rule can ask who depends on it (`count(^inherits_from: ...) =
0`). An `error` finding refuses the untrack (`SLDBRuleViolationError`: nothing is removed, and
`delete_document` keeps the file); alerts are routed and returned.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.rules.rule_graph import rule_graph
from sldb.stores.rules.rules_on_transition import has_rules, payload_findings
from sldb.core.exceptions import SLDBRuleViolationError
from sldb.core.finding import split
from sldb.core.finding_route import route


def check_on_delete(store_path: Path, node: str) -> list[dict[str, Any]]:
    """Evaluate the `on_delete` rules on `node` (`Model:name`); raise on an error, else return
    the alerts as `Finding.as_dict()` (they are also routed)."""
    if not has_rules(store_path):
        return []
    graph = rule_graph(store_path, None)
    errors, alerts = split(payload_findings(graph, "on_delete", node, graph.payload(node)))
    route(alerts)
    if errors:
        raise SLDBRuleViolationError(errors)
    return [alert.as_dict() for alert in alerts]
