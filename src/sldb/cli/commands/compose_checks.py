"""What `docs compose` refuses before projecting, and how `--check` judges the result."""

from __future__ import annotations

import difflib
import sys
from pathlib import Path
from typing import Any


def flag_error(args: Any) -> int | None:
    """Print why the flag combination is refused and return 2; `None` when it may proceed."""
    if getattr(args, "check", False) and (args.output == "-" or args.format != "markdown"):
        print("docs compose --check requires -o <file> with --format markdown", file=sys.stderr)
        return 2
    if getattr(args, "generated_header", False) and args.format != "markdown":
        print("docs compose --generated-header requires --format markdown", file=sys.stderr)
        return 2
    return None


def check_composed(args: Any, expected: str, res: dict) -> int:
    """`--check`: 0 only when the output file exists, has no unresolved transclusions and
    already holds the composed document; otherwise print why (with the diff) and return 1."""
    out = Path(args.output)
    if res["unresolved"]:
        print(f"docs compose --check: unresolved transclusions: {', '.join(res['unresolved'])}", file=sys.stderr); return 1
    if not out.exists():
        print(f"docs compose --check: {out} does not exist; the projected document differs", file=sys.stderr); return 1
    actual = out.read_text(encoding="utf-8")
    if actual == expected:
        return 0
    _print_diff(out, actual, expected)
    return 1


def _print_diff(out: Path, actual: str, expected: str) -> None:
    print(f"docs compose --check: {out} differs from the composed document", file=sys.stderr)
    sys.stderr.writelines(difflib.unified_diff(actual.splitlines(keepends=True), expected.splitlines(keepends=True), fromfile=str(out), tofile="composed"))
