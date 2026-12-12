"""Absolute machine paths held in a document's declared reference fields, and their rewrite.

A declared reference field (`__references__`, `__containment__`, `__reference_models__`,
`__compositions__`) that holds `/home/alguna-maquina/.../n.md` names that machine and that
checkout: no other machine can resolve it. `stores check` reports each such value; the
rewrite (`stores check --apply`) replaces it with the form any machine resolves:

* under this project's root: relative to it, with no prefix;
* under a linked store's root: `<link>:<path inside it>` -- the link read through
  `sldb.store.link_path.resolve_link`, so a link whose recorded path is gone on this
  machine still resolves to the store this machine's catalog knows under the link's name;
* a path that does not exist here (written on another machine): rewritten only when what
  follows the folder holding this project (the ecosystem folder) names exactly one
  candidate root without ambiguity.

Anything else stays reported, with the reason it cannot be rewritten. The rules mirror the
desk doctor that first implemented this scan, minus its desk-specific forms: here a
neighbour is a linked store, named by its link, not by a registry of repositories.
"""

from __future__ import annotations

import json
import re
from pathlib import Path, PurePosixPath
from typing import Any

CODE = "store/absolute-path"


def reference_fields(model_type: Any) -> list[str]:
    """The fields `model_type` declares as holding references to other documents or paths."""
    fields: list[str] = []
    for names in (
        list(getattr(model_type, "__containment__", {}) or {}),
        list(getattr(model_type, "__references__", []) or []),
        list(getattr(model_type, "__reference_models__", {}) or {}),
        list(getattr(model_type, "__compositions__", {}) or {}),
    ):
        for name in names:
            if name not in fields:
                fields.append(name)
    return fields


def looks_absolute(value: str) -> bool:
    """Whether `value` is written as an absolute path (not a URL, a `Model:name` id or prose)."""
    text = value.strip()
    if not text.startswith("/") or text.startswith("//") or re.search(r"\s", text) or len(text) < 2:
        return False
    return "/" in text[1:] or Path(text).exists()


def scan_absolute_refs(store_path: Path, project_root: Path, pythonpath: str | None = None) -> list[dict[str, Any]]:
    """One entry per absolute path in a declared reference field of a tracked document.

    Each entry is `{document, model, path, field, index, value, replacement, reason}`:
    `index` is the position when the field holds a list, else None; `replacement` is the
    value to write, or None with `reason` saying why it cannot be decided.
    """
    from sldb.api.model_registry.model_reference import resolve_model_ref
    from sldb.store.query import load_runtime_documents

    root = Path(project_root).resolve()
    candidates = _candidates(store_path, root)
    found: list[dict[str, Any]] = []
    for doc in load_runtime_documents(store_path, resolve_model_ref, pythonpath, accepted_only=True):
        if doc.model_type is None or not isinstance(doc.payload, dict):
            continue
        for field in reference_fields(doc.model_type):
            for index, value in _values(doc.payload.get(field)):
                if not looks_absolute(value):
                    continue
                replacement, reason = _resolve(root, candidates, value)
                found.append({"document": doc.name, "model": doc.model_name, "path": doc.path, "field": field, "index": index, "value": value.strip(), "replacement": replacement, "reason": reason, "payload": doc.payload})
    return found


def rewrite_absolute_refs(store_path: Path, project_root: Path, pythonpath: str | None = None, *, subjects: set[str] | None = None) -> list[dict[str, Any]]:
    """Rewrite every resolvable absolute reference (`--apply`), in one transaction.

    Returns one `{subject, field, value, replacement, ok}` per rewritten entry, restricted
    to `subjects` (`Model:document`) when given; on any failure the transaction restores
    every document and each entry is reported with `ok` False.
    """
    from sldb.api.documents.transaction import transaction

    entries = [e for e in scan_absolute_refs(store_path, project_root, pythonpath) if e["replacement"] is not None]
    if subjects is not None:
        entries = [e for e in entries if f"{e['model']}:{e['document']}" in subjects]
    ran = [{"subject": f"{e['model']}:{e['document']}", "field": e["field"], "value": e["value"], "replacement": e["replacement"], "ok": True} for e in entries]
    if not entries:
        return ran
    try:
        with transaction(store_path, pythonpath) as tx:
            for path, payload in _payloads(entries):
                tx.update(path, payload)
    except Exception:  # noqa: BLE001 - the transaction already restored every document
        for item in ran:
            item["ok"] = False
    return ran


def _payloads(entries: list[dict[str, Any]]) -> list[tuple[str, dict[str, Any]]]:
    """`(document path, new payload)` per document, with its entries' replacements applied."""
    grouped: dict[tuple[str, str], dict[str, Any]] = {}
    for entry in entries:
        key = (entry["model"], entry["document"])
        if key not in grouped:
            grouped[key] = {"path": entry["path"], "payload": json.loads(json.dumps(entry["payload"]))}
        payload = grouped[key]["payload"]
        if entry["index"] is None:
            payload[entry["field"]] = entry["replacement"]
        else:
            values = payload.get(entry["field"])
            if isinstance(values, list) and entry["index"] < len(values):
                values[entry["index"]] = entry["replacement"]
    return [(group["path"], group["payload"]) for group in grouped.values()]


def _values(value: Any) -> list[tuple[int | None, str]]:
    """A reference field's values as `(index, text)`; a scalar holds one, a list one per item."""
    if isinstance(value, list):
        return [(i, item.strip()) for i, item in enumerate(value) if isinstance(item, str) and item.strip()]
    return [(None, value.strip())] if isinstance(value, str) and value.strip() else []


def _candidates(store_path: Path, root: Path) -> list[tuple[Path, str | None]]:
    """`(root, link name or None)` for this project and each linked store, resolved here.

    The linked roots come from `store_links`, which reads each link through
    `link_path.resolve_link`: the recorded path when a store is there, else the store this
    machine's catalog knows under the link's name.
    """
    from sldb.api.stores.store_links import store_links

    candidates = [(root, None)]
    for link in store_links(store_path):
        linked = Path(link["resolved"]).resolve()
        linked_root = linked.parent if linked.name == ".sldb" else linked
        if linked_root != root:
            candidates.append((linked_root, link["name"]))
    return candidates


def _resolve(root: Path, candidates: list[tuple[Path, str | None]], value: str) -> tuple[str | None, str]:
    """The value to write for the absolute `value`, or why it cannot be rewritten."""
    path = Path(value.strip())
    if path.exists():
        resolved = path.resolve()
        hits = [(base, _under(resolved, base)) for base, _ in candidates]
        hits = [(base, rest) for base, rest in hits if rest is not None]
        if not hits:
            return None, "the path exists here but is under neither this project nor a linked store"
        base, rest = max(hits, key=lambda hit: len(hit[0].parts))
        return _format(root, candidates, base, rest)
    return _resolve_foreign(root, candidates, path)


def _resolve_foreign(root: Path, candidates: list[tuple[Path, str | None]], path: Path) -> tuple[str | None, str]:
    """Place a path that is not here by the ecosystem folder (the folder holding this project)."""
    ecosystem = root.parent.name
    parts = path.parts[1:]
    marks = [i for i, part in enumerate(parts) if part == ecosystem]
    if not marks:
        return None, f"the path does not exist here and has no '{ecosystem}' folder to place it by"
    found: dict[Path, PurePosixPath] = {}
    for i in marks:
        suffix = parts[i + 1:]
        best: tuple[Path, int] | None = None
        for base, _name in candidates:
            for rel in _relative_names(root, base, _name):
                if rel and tuple(suffix[:len(rel)]) == rel and (best is None or len(rel) > best[1]):
                    best = (base, len(rel))
        if best is not None:
            base, taken = best
            found[base] = PurePosixPath(*suffix[taken:]) if suffix[taken:] else PurePosixPath(".")
    if not found:
        tail = "/".join(parts[marks[-1] + 1:]) or "(nothing)"
        return None, f"what follows '{ecosystem}' ({tail}) names neither this project nor a linked store"
    if len(found) > 1:
        names = ", ".join(sorted(name or base.name for base, name in candidates if base in found))
        return None, f"ambiguous: '{ecosystem}' appears more than once and places the path in {names}"
    ((base, rest),) = found.items()
    return _format(root, candidates, base, rest)


def _relative_names(root: Path, base: Path, name: str | None) -> list[tuple[str, ...]]:
    """How `base` is named after the ecosystem folder: its path relative to it, its folder
    name, and its link name -- each a prefix a foreign absolute path may carry."""
    names: list[tuple[str, ...]] = []
    try:
        names.append(base.relative_to(root.parent).parts)
    except ValueError:
        pass
    for candidate in (base.name, name):
        if candidate and (candidate,) not in names:
            names.append((candidate,))
    return names


def _format(root: Path, candidates: list[tuple[Path, str | None]], base: Path, rest: PurePosixPath) -> tuple[str | None, str]:
    if rest.as_posix() == ".":
        return None, "the path is a repository root itself, which a relative or linked reference cannot name"
    if base == root:
        return rest.as_posix(), ""
    name = next((name for candidate, name in candidates if candidate == base), None)
    return (f"{name}:{rest.as_posix()}" if name else None), "" if name else "the linked store has no name to reference it by"


def _under(path: Path, base: Path) -> PurePosixPath | None:
    try:
        return PurePosixPath(path.relative_to(base).as_posix())
    except ValueError:
        return None


__all__ = ["CODE", "looks_absolute", "reference_fields", "rewrite_absolute_refs", "scan_absolute_refs"]
