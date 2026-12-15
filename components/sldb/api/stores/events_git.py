"""Git events of the write-event stream (`events` in `events.py`)."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sldb.api.stores.indexed_documents import indexed_documents
from sldb.ports.git import git_output

_SEP = "\x1f"
_GIT_ACTION = {"A": "create", "M": "update", "T": "update", "D": "delete", "R": "move", "C": "create"}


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
    data = {"model": held["model"] if held else None, "name": held["name"] if held else None,
            "path": path, "action": _GIT_ACTION[status[0]], "at": date, "by": None, "via": "git",
            "authority": None, "batch_id": None, "source": "git", "after_hash": None,
            "reverted_at": None, "commit": sha, "commit_author": author}
    return {"id": f"git:{sha}:{path}", "source": "git", "type": f"sldb.document.{data['action']}",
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
