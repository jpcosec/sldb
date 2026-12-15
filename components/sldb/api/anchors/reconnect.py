"""Where a symbol went when its name is gone (code-anchoring.md §5): selfdoc's rename heuristic
over per-node fingerprints. Candidates of the same kind, the same file first, then the whole
project; a candidate matches when its body is the same, or its shape and docstring are.
One candidate: reconnected. None or several: lost, with the candidates listed.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.models.code_ref import code_ref

_NODES = ("body", "shape", "docstring")


def candidates(root: Path | None, path: str, kind: str, seen: dict[str, Any], same_file: list[dict] | None) -> list[str]:
    """The refs of the symbols that look like what the anchor saw; the same file's first.
    With `root` None only `same_file` is considered: nothing is read from disk."""
    here = same_file_candidates(same_file or [], kind, seen)
    if here or root is None:
        return here
    return [ref_of(f) for f in project_compact_facts(root) if f["path"] != path and matches(f, kind, seen)]


def same_file_candidates(facts: list[dict], kind: str, seen: dict[str, Any]) -> list[str]:
    """The refs of the matching candidates among one file's facts."""
    return [ref_of(f) for f in facts if matches(f, kind, seen)]


def matches(fact: dict, kind: str, seen: dict[str, Any]) -> bool:
    """Whether `fact` looks like what the anchor saw: same body, or same shape and docstring."""
    if fact["kind"] != kind or fact["kind"] == "module":
        return False
    now = fact["fingerprints"]
    return now["body"] == seen.get("body") or (now["shape"] == seen.get("shape") and now["docstring"] == seen.get("docstring"))


def ref_of(fact: dict) -> str:
    """The `code:` ref of one fact (its module fact names the file itself)."""
    return code_ref(fact["path"], _qualified(fact)) if fact["kind"] != "module" else code_ref(fact["path"], "")


def project_compact_facts(root: Path) -> list[dict[str, Any]]:
    """Every candidate fact of the project under `root`, compact (path, kind, id, name, the
    three fingerprints a match reads), scanned file by file: one file's full facts at a time,
    dropped before the next, never the whole tree's facts at once."""
    from sldb.code.files import find_files
    from sldb.code.scan import scan_file

    out = []
    for rel in find_files(root):
        try:
            out.extend(_compact(f) for f in scan_file(rel, root))
        except (OSError, UnicodeDecodeError):
            continue
    return out


def _compact(fact: dict) -> dict[str, Any]:
    fp = fact.get("fingerprints") or {}
    return {"path": fact["path"], "kind": fact["kind"], "id": fact["id"], "qualified_name": fact.get("qualified_name", ""),
            "fingerprints": {node: fp.get(node) for node in _NODES}}


def _qualified(fact: dict) -> str:
    """The qualified name with the scanner's `~n` suffix, as the reference form wants it."""
    suffix = fact["id"][len(fact["id"].split("~")[0]):]
    return fact["qualified_name"] + suffix
