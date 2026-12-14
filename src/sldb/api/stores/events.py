"""The store's write-event stream, derived from the evidence the store already keeps.

`events(store, desde=<cursor>)` (docs/architecture/write-event-stream.md, phase 1) merges,
oldest first, the three evidence sources and deduplicates them the way `recent_writes` does:

- the write journal of `apply_batch` and the provenance stamp of a direct
  `create_document`/`save_document_payload`, via `recent_writes` (`source` is
  `"write_journal"` or `"provenance"`);
- the git range `cursor..HEAD` (`source` is `"git"`): what arrived by pull or was
  committed by hand, after the cursor's HEAD. A git event the journal or a stamp
  already reported for the same document at the same time is dropped.

Each event is a CloudEvents-shaped envelope `{id, source, type, time, subject, data}`:
`id` is stable across calls, `subject` is `"<model>:<name>"` (the path for a committed
file the index does not track), and `data` carries the `recent_writes` fields plus, for
git events, the commit and its author (`by` stays None: git authorship is not the
provenance `by` the API stamps).

The returned `cursor` is opaque and composite — the last journal order, the HEAD the git
range reached, and the provenance event ids already delivered — so polling again from it
repeats nothing. With no cursor, journal and provenance are replayed from the start and
the git range is empty: there is no previous HEAD to range from until a first call fixes
one. Nothing here writes to the store, subscribes, or serves; it is a read to poll.
"""

from __future__ import annotations

import base64
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sldb.api.stores.indexed_documents import indexed_documents
from sldb.api.stores.open_store import open_store
from sldb.api.stores.recent_writes import recent_writes
from sldb.core.exceptions import SLDBValidationError
from sldb.ports.git import git_output
from sldb.store import write_journal

_SEP = "\x1f"
_PRIORITY = {"write_journal": 0, "provenance": 1, "git": 2}
_GIT_ACTION = {"A": "create", "M": "update", "T": "update", "D": "delete", "R": "move", "C": "create"}


def events(store: str | Path | None, desde: str | None = None, hasta: str | None = None) -> dict[str, Any]:
    """Events since `desde` (an opaque cursor from a previous call; None starts at the
    beginning of the journal/provenance evidence and fixes git's HEAD), oldest first, as
    `{events, cursor}`. `hasta` bounds the git range (default `HEAD`); the journal and
    provenance evidence is not time-bounded by it.
    """
    cursor = _decode(desde)
    location = open_store(store, mode="readonly")
    writes = recent_writes(store)
    orders = {e["batch_id"]: e["order"] for e in write_journal.entries(location.store_path)}
    found = _write_events(list(reversed(writes)), orders, cursor)
    head = _resolve(location.project_root, hasta or "HEAD")
    found += _git_events(location, cursor["git"], head, writes) if cursor["git"] and head else []
    found.sort(key=lambda e: (e["time"] or "", _PRIORITY[e["source"]]))  # stable: keeps each source's order
    return {"events": found, "cursor": _encode(_next(cursor, writes, orders, head))}


def _write_events(writes: list[dict[str, Any]], orders: dict[str, int], cursor: dict[str, Any]) -> list[dict[str, Any]]:
    """Journal/provenance envelopes of `recent_writes` not yet delivered by the cursor."""
    seen = set(cursor["provenance"])
    found = []
    for write in writes:
        ident = _write_id(write)
        if write["source"] == "write_journal":
            if orders.get(write["batch_id"], 0) > cursor["journal"]:
                found.append(_envelope(write, ident))
        elif ident not in seen:
            found.append(_envelope(write, ident))
    return found


def _write_id(write: dict[str, Any]) -> str:
    """Stable id of a `recent_writes` entry, across calls."""
    if write["source"] == "write_journal":
        return f"write_journal:{write['batch_id']}:{write['model']}:{write['name']}:{write['action']}"
    return f"provenance:{write['model']}:{write['name']}:{write['at']}:{write['after_hash']}"


def _envelope(write: dict[str, Any], ident: str) -> dict[str, Any]:
    """One `recent_writes` entry as a CloudEvents-shaped event."""
    action = write["action"] or "write"
    return {"id": ident, "source": write["source"], "type": f"sldb.document.{action}",
            "time": write["at"], "subject": f"{write['model']}:{write['name']}", "data": write}


def _git_events(location: Any, since: str, head: str, writes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Committed changes in `since..head` over tracked paths, minus what `writes` reported."""
    root = location.project_root
    out = git_output(root, "log", "--reverse", f"--format=%H{_SEP}%cI{_SEP}%an", f"{since}..{head}", "--name-status")
    if not out:
        return []
    by_path = {d["path"]: d for d in indexed_documents(location.store_path)}
    reported = {(w["model"], w["name"], w["at"]) for w in writes}
    return [e for e in _parsed_git(root, out, by_path) if (e["data"]["model"], e["data"]["name"], e["time"]) not in reported]


def _parsed_git(root: Path, out: str, by_path: dict[str, dict[str, str]]) -> list[dict[str, Any]]:
    """`git log --name-status` output (oldest first) as git events."""
    prefix = _prefix(root)
    found, commit = [], None
    for line in out.splitlines():
        if _SEP in line:
            commit = tuple(line.split(_SEP, 2))
        elif line[:1] in _GIT_ACTION and "\t" in line and commit:
            found.append(_git_event(commit, line, by_path, prefix))
    return found


def _git_event(commit: tuple[str, str, str], line: str, by_path: dict[str, dict[str, str]], prefix: str) -> dict[str, Any]:
    """One line of `git log --name-status` as an event of the commit that touched it."""
    status, _, paths = line.partition("\t")
    path = _project_path(paths.split("\t")[-1], prefix)
    held = by_path.get(path)
    sha, date, author = commit[0], _utc(commit[1]), commit[2]
    action = _GIT_ACTION[status[0]]
    data = {"model": held["model"] if held else None, "name": held["name"] if held else None,
            "path": path, "action": action, "at": date, "by": None, "via": "git",
            "authority": None, "batch_id": None, "source": "git", "after_hash": None,
            "reverted_at": None, "commit": sha, "commit_author": author}
    return {"id": f"git:{sha}:{path}", "source": "git", "type": f"sldb.document.{action}",
            "time": date, "subject": f"{held['model']}:{held['name']}" if held else path, "data": data}


def _utc(date: str) -> str:
    """A git ISO date as UTC `Z`, the provenance stamps' own format, so times sort together."""
    try:
        parsed = datetime.fromisoformat(date)
    except ValueError:
        return date
    return parsed.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _prefix(root: Path) -> str:
    """`root` relative to the git top level (`""` when they coincide or git is absent)."""
    top = git_output(root, "rev-parse", "--show-toplevel")
    if not top:
        return ""
    try:
        rel = root.resolve().relative_to(Path(top.strip()).resolve())
    except ValueError:
        return ""
    return "" if str(rel) == "." else rel.as_posix() + "/"


def _project_path(path: str, prefix: str) -> str:
    """A top-level-relative git path as project-relative."""
    return path[len(prefix):] if prefix and path.startswith(prefix) else path


def _resolve(root: Path, rev: str) -> str:
    """The sha `rev` names in `root`; `""` outside git or for an unknown revision."""
    out = git_output(root, "rev-parse", rev)
    return out.strip() if out else ""


def _next(cursor: dict[str, Any], writes: list[dict[str, Any]], orders: dict[str, int], head: str) -> dict[str, Any]:
    """The cursor after this call: journal and git advanced, provenance ids accumulated."""
    return {"v": 1, "journal": max([cursor["journal"], *orders.values()]),
            "git": head or cursor["git"],
            "provenance": sorted(set(cursor["provenance"]) | {_write_id(w) for w in writes if w["source"] == "provenance"})}


def _encode(cursor: dict[str, Any]) -> str:
    """The opaque composite cursor: base64url of its JSON form."""
    raw = json.dumps(cursor, sort_keys=True, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode()


def _decode(desde: str | None) -> dict[str, Any]:
    """The cursor `desde` names; no cursor is the beginning of every source, and a
    malformed one is refused instead of silently replaying or skipping history."""
    if desde is None:
        return {"v": 1, "journal": 0, "git": "", "provenance": []}
    try:
        cursor = json.loads(base64.urlsafe_b64decode(desde.encode()))
        return {"v": 1, "journal": int(cursor["journal"]), "git": str(cursor["git"]),
                "provenance": [str(p) for p in cursor["provenance"]]}
    except Exception as exc:
        raise SLDBValidationError(f"invalid events cursor: {desde!r}") from exc
