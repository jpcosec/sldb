"""The store's recent writes, with date and provenance: what changed lately, and who did it.

Two sources the store already keeps, merged newest first (docs/architecture/journal-authority.md):

- the write journal of `apply_batch` (`sldb.store.write_journal`): one event per
  document a batch touched, with the batch's actor and time, the action, and the
  content hash the batch left (`after_hash`; None when it removed the document);
  a batch later undone says so in `reverted_at`.
- the provenance block of each tracked document still in the index: a direct
  `create_document`/`save_document_payload` stamps `by`/`at`/`via` there. Such an
  entry is reported only when it is newer than every journal batch that touched
  the same document — an older or equal stamp is the batch's own write, already
  covered by its journal event.

Writes that left neither a journal batch nor a provenance stamp (usable
evidence was never recorded for them) do not appear; the committed past is
`document_history`'s git walk, per document.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.open_store import open_store
from sldb.store import write_journal
from sldb.store.io import load_documents_index, load_models_index, load_store_index
from sldb.store.layout import project_root


def recent_writes(store: str | Path | None, limit: int | None = None, since: str | None = None) -> list[dict[str, Any]]:
    """Recent writes of the store, newest first, each `{model, name, path, action, at, by, via,
    authority, batch_id, source, after_hash}` (`source` is `"write_journal"` or `"provenance"`).

    `since` keeps writes at or after that ISO date/instant; `limit` caps the
    list after ordering. A document with no write evidence (no journal batch, no
    provenance stamp) is absent, however recently it was tracked by hand.
    """
    location = open_store(store, mode="readonly")
    current = _current_documents(location.store_path)
    events: list[dict[str, Any]] = []
    _journal_events(location.store_path, current, events)
    _provenance_events(current, events)
    events.sort(key=lambda e: (e["at"], e["_seq"]), reverse=True)
    kept = [e for e in events if since is None or e["at"] >= since]
    return [{k: v for k, v in e.items() if k != "_seq"} for e in (kept[:limit] if limit is not None else kept)]


def _journal_events(store_path: Path, current: dict[tuple[str, str], Any], events: list[dict[str, Any]]) -> None:
    for entry in write_journal.entries(store_path):
        for doc in entry["documents"]:
            events.append(_journal_event(entry, doc, current.get((doc.get("model"), doc["id"])), len(events)))


def _journal_event(entry: dict[str, Any], doc: dict[str, Any], held: Any, seq: int) -> dict[str, Any]:
    """One document of a journal entry as a write event; its path is the current one, else the one it had."""
    return {
        "model": doc.get("model"), "name": doc["id"],
        "path": held.path if held is not None else (doc.get("before") or {}).get("path"),
        "action": doc["action"], "at": entry["at"], "by": entry["actor"],
        "via": "apply_batch", "authority": None, "batch_id": entry["batch_id"],
        "source": "write_journal", "after_hash": doc["after_hash"],
        "reverted_at": entry.get("reverted_at"), "_seq": seq,
        **({"reason": doc["reason"]} if doc.get("reason") else {}),
    }


def _provenance_events(current: dict[tuple[str, str], Any], events: list[dict[str, Any]]) -> None:
    journaled_at = {(event["model"], event["name"]): event["at"] for event in events}  # oldest first: the last wins
    for (model, name), doc in current.items():
        stamp = doc.provenance
        if _stamped_after(stamp, journaled_at.get((model, name), "")):
            events.append(_provenance_event(model, name, doc, stamp, len(events)))


def _stamped_after(stamp: dict[str, Any] | None, journaled: str) -> bool:
    """A real provenance stamp newer than the last journaled write (that batch already reported it)."""
    return bool(stamp and stamp.get("at") and stamp["at"] not in (0, "0") and stamp["at"] > journaled)


# The write a provenance stamp's `via` names: `create_document` created the document, a payload
# save updated it. Only the last stamp survives, so a create followed by an update reads as the update.
_STAMPED_ACTIONS = {"create_document": "create", "save_document_payload": "update"}


def _provenance_event(model: str, name: str, doc: Any, stamp: dict[str, Any], seq: int) -> dict[str, Any]:
    """A write known only by the document's provenance stamp, as a write event."""
    return {
        "model": model, "name": name, "path": doc.path, "action": _STAMPED_ACTIONS.get(stamp.get("via")),
        "at": stamp["at"], "by": stamp.get("by"), "via": stamp.get("via"),
        "authority": stamp.get("authority"), "batch_id": None,
        "source": "provenance", "after_hash": doc.content_hash,
        "reverted_at": None, "_seq": seq,
    }


def _current_documents(store_path: Path) -> dict[tuple[str, str], Any]:
    """`(model, name) -> index entry` for every tracked document, provenance included."""
    root = project_root(store_path)
    found: dict[tuple[str, str], Any] = {}
    for entry in load_store_index(store_path).models:
        m_idx = load_models_index(root / entry.models_index)
        for doc in load_documents_index(root / m_idx.documents_index).documents:
            found[(entry.name, doc.name)] = doc
    return found
