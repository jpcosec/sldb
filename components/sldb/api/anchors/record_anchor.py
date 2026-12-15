"""What a symbol looks like now: the `code` block an anchor keeps (code-anchoring.md §2)."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

from sldb.models.code_ref import code_ref, parse_code_ref
from sldb.code.fingerprints import NORMALIZATION
from sldb.code.runtime import grammar_of

from sldb.api.anchors.selection_sections import find_section, parse_text_ref, text_ref

SCANNER = "treesitter-symbols/1"
TEXT_SCANNER = "markdown-sections/1 (sldb.api.anchors.selection_sections)"


def record_anchor(root: Path, ref: str) -> dict[str, Any]:
    """`{ref, kind, seen, normalization, recorded_with}` of the symbol or text section `ref` names under `root`
    (`code:<path>::<qualified_name>` for code, `<path>#<section>` for Markdown/text).

    Raises:
        ValueError: The reference is malformed, the file is missing or does not parse, or the
            symbol is not in it (the message names which).
        TreeSitterUnavailable: The `[code]` extra is not installed.
    """
    parsed = parse_code_ref(ref)
    if parsed is None:
        return _record_text(root, ref)
    path, name = parsed
    found = symbol_of(root, path, name)
    if found is None:
        raise ValueError(f"no symbol {name!r} in {path} (or the file is missing)")
    return {"ref": code_ref(path, name), "kind": found["kind"], "seen": dict(found["fingerprints"]), "normalization": NORMALIZATION, "recorded_with": recorded_with(path)}


def _record_text(root: Path, ref: str) -> dict[str, Any]:
    """The block of a `<path>#<section>` text reference: the section's own fingerprints."""
    parsed = parse_text_ref(ref)
    if parsed is None:
        raise ValueError(f"invalid code reference: {ref!r} (expected code:<path>::<qualified_name> or <path>#<section>)")
    path, title = parsed
    found = find_section((root / path).read_text(encoding="utf-8", errors="replace"), title) if (root / path).is_file() else None
    if found is None:
        raise ValueError(f"no section {title!r} in {path} (or the file is missing)")
    return {"ref": text_ref(path, title), "kind": found["kind"], "seen": dict(found["fingerprints"]), "normalization": NORMALIZATION, "recorded_with": TEXT_SCANNER}


def symbols_of(root: Path, path: str) -> list[dict[str, Any]] | None:
    """The facts of one file, or None when it is missing; `attrs.has_error` on the module fact says it did not parse clean."""
    from sldb.code.scan import scan_file

    return scan_file(path, root) if (root / path).is_file() else None


def symbol_of(root: Path, path: str, name: str) -> dict[str, Any] | None:
    """The fact whose qualified name (with its `~n` suffix, if any) is `name`; the module for an empty name."""
    return symbol_in(symbols_of(root, path), name)


def symbol_in(facts: list[dict[str, Any]] | None, name: str) -> dict[str, Any] | None:
    """`symbol_of` over facts already scanned: no second reading or parsing of the file."""
    if not facts:
        return None
    wanted = name or facts[0]["qualified_name"]
    module = facts[0]["id"]
    return next((f for f in facts if (f["id"] if f["kind"] == "module" else f["id"].removeprefix(module + ".")) == wanted or (f["kind"] == "module" and not name)), None)


def recorded_with(path: str = ".py") -> str:
    """The scanner and the grammar package with its version; for TS/JS also which grammar read it (`typescript` or `tsx`)."""
    grammar, module, _ = grammar_of(path)
    package = module.replace("_", "-")
    try:
        release = version(package)
    except PackageNotFoundError:
        release = "?"
    return f"{SCANNER} ({package} {release})" if grammar == "python" else f"{SCANNER} ({package} {release}, {grammar})"
