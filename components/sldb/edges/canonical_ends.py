"""`sldb.api.canonicalize_relation_ends(store, *, apply=False, pythonpath=None)` (AD08): the
`source_id` and `target_id` of every RelationDoc of the store written in an old spelling
(`Model:name`, `store:Model:name`, `sldb://...`, `st.{Model}...`, `docs/Model/name`) rewritten to
its canonical address (`st/Model/name`, `store:st/Model/name`, with the path inside the document
kept). A `file:<path>` end and an end already canonical stay as they are; an end that is no
address at all is left alone too: `edges check` reports it. Without `apply` nothing is written;
with it every change goes in one transaction, all or nothing. Running it twice changes nothing
the second time. An edge the store already read (`Model:name`) stays the same edge; an end in one
of the other old spellings, which `edges check` reported as no tracked document, is read from then on.
"""

from __future__ import annotations

from contextlib import nullcontext
from pathlib import Path

from sldb.edges.canonical_end_change import EndChange
from sldb.edges.canonical_ends_report import CanonicalEndsReport
from sldb.store.address_error import AddressError
from sldb.store.address_format import format_address
from sldb.store.address_legacy import normalize_legacy
from sldb.store.address_retired import migrated
from sldb.store.edge_index.node_ids import RELATION_MODEL, doc_node_id, file_path
from sldb.stores.documents.document_payload import runtime_document
from sldb.stores.documents.select_documents import select_documents
from sldb.stores.documents.transaction import Transaction, transaction as open_transaction
from sldb.stores.open_store import open_store

ENDS = ("source_id", "target_id")


def canonical_end(value: str) -> str:
    """The canonical address of one RelationDoc end; a `file:` end or text that is no address comes back unchanged."""
    if file_path(value) is not None:
        return value
    try:
        old = migrated(value)
        return format_address(old if old is not None else normalize_legacy(value))
    except AddressError:
        return doc_node_id(value) if value.count(":") == 2 and "/" not in value else value


def canonicalize_relation_ends(store: str | Path | None, *, apply: bool = False, pythonpath: str | None = None, transaction: Transaction | None = None) -> CanonicalEndsReport:
    """Rewrite every old-spelled RelationDoc end of `store` to its canonical address; see the module."""
    store_path = open_store(store, mode="default" if apply else "readonly").store_path
    plans = [plan for row in select_documents(store_path, {"model": RELATION_MODEL}) if (plan := _planned(store_path, pythonpath, row["name"]))[2]]
    if apply and plans:
        with nullcontext(transaction) if transaction is not None else open_transaction(store_path, pythonpath) as tx:
            for path, payload, _ in plans:
                tx.update(path, payload)
    return CanonicalEndsReport(applied=apply and bool(plans), changed=[change for plan in plans for change in plan[2]])


def _planned(store_path: Path, pythonpath: str | None, name: str) -> tuple[str, dict, list[EndChange]]:
    """(path, new payload, changes) of one RelationDoc."""
    doc = runtime_document(store_path, pythonpath, f"{RELATION_MODEL}/{name}")
    payload, changes = dict(doc.payload), []
    for end in ENDS:
        before = str(payload.get(end) or "")
        if before and (after := canonical_end(before)) != before:
            payload[end] = after
            changes.append(EndChange(document=f"{RELATION_MODEL}:{name}", field=end, before=before, after=after))
    return doc.path, payload, changes
