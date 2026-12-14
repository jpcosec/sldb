"""The write half of `rewrite_references`: the planned payloads first, then each mentioning file
re-read and rewritten through `replace_text`, in one transaction that tolerates exactly the
`on_write` errors the rewritten documents already had."""

from __future__ import annotations

from contextlib import nullcontext
from typing import Any

from sldb.api.documents.replace_text import replace_text
from sldb.api.documents.transaction import Transaction, transaction as open_transaction
from sldb.api.documents.transaction_state import active_state
from sldb.api.edges.project_graph.project_graph import ProjectGraph
from sldb.api.edges.reference_target import Target
from sldb.api.edges.referrers import Hit
from sldb.api.edges.rewrite_plan import Plan, planned_text, preexisting_findings
from sldb.api.stores.store_location import StoreLocation


def write_planned(location: Any, pythonpath: str | None, transaction: Any, graph: Any, targets: tuple[Any, Any], plans: list, fields: dict, mentions: dict) -> None:
    """Write the planned rewrite, tolerating the `on_write` errors its documents already had.
    With no replacement (`new` is None) only the fields go: a removed target's mentions stay."""
    found, new = targets
    tolerated = preexisting_findings(location, pythonpath, list(fields), list(mentions) if new is not None else [])
    _write(location, pythonpath, transaction, plans, [(path, hits) for path, hits in mentions.items() if new is not None], graph, found, new, tolerated)


def _write(location: StoreLocation, pythonpath: str | None, transaction: Transaction | None, plans: list[Plan], mentions: list[tuple[str, list[Hit]]], graph: ProjectGraph | None, target: Target, replacement: Target | None, tolerated: dict[str, list] | None = None) -> None:
    """Payloads first, then each mentioning file re-read (a document may be both) and rewritten through `replace_text`.

    `tolerated` (per node, the pre-existing `on_write` errors) is registered in the transaction
    before any write, so every write path of the rewrite — payload save, deferred flush and
    text replacement alike — refuses only errors the rewrite introduces."""
    with nullcontext(transaction) if transaction is not None else open_transaction(location.store_path, pythonpath) as tx:
        if tolerated and (state := active_state(location.store_path)) is not None:
            for node, findings in tolerated.items():
                state.tolerate_findings(node, findings)
        for path, payload, _ in plans:
            tx.update(path, payload)
        for path, hits in mentions:
            _, text, new_text, _, _ = planned_text(location, graph, pythonpath, path, hits, target, replacement)
            if new_text != text:
                replace_text(location.store_path, path, text, new_text, count=1, transaction=tx, pythonpath=pythonpath)
