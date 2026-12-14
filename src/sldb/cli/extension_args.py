"""Taking the global, leading `--extension SPEC` flags off the CLI arguments.

The flag is taken off before parsing (like the global `--actor`) because the extension's verbs
must exist in the parser before the verb itself is parsed. `--extension=SPEC` is accepted too.
"""

from __future__ import annotations


def take_extensions(argv: list[str]) -> tuple[list[str], list[str]]:
    """The leading `--extension SPEC` values and the remaining arguments."""
    specs: list[str] = []
    i = 0
    while i < len(argv):
        taken = _take_one(argv, i)
        if taken is None:
            break
        spec, i = taken
        specs.append(spec)
    return specs, argv[i:]


def _take_one(argv: list[str], i: int) -> tuple[str, int] | None:
    token = argv[i]
    if token == "--extension":
        return _value_after(argv, i)
    if token.startswith("--extension="):
        value = token.partition("=")[2]
        if not value:
            raise ValueError("--extension needs a MODULE:FUNCTION value")
        return value, i + 1
    return None


def _value_after(argv: list[str], i: int) -> tuple[str, int]:
    if i + 1 >= len(argv):
        raise ValueError("--extension needs a MODULE:FUNCTION value")
    return argv[i + 1], i + 2
