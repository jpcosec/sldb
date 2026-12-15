"""Expand `docs create --model M --<field> <value>` into the payload positional the parser expects.

The model's fields are only known once the store resolves the model, so the (static)
parser cannot declare them; the dispatcher rewrites the argv before parsing instead.
"""

from __future__ import annotations

import sys
from typing import Any

import yaml

from sldb.cli.commands.docs_create_flag_values import KNOWN_OPTS, VALUE_OPTS, field_for, put_value, raw_value
from sldb.cli.commands.docs_create_help import model_fields, print_create_help
from sldb.core.exceptions import SLDBError


def expand_docs_create_flags(argv: Any) -> list[str] | int | None:
    """The rewritten argv, `0` when `--help` was printed, or `None` to leave argv untouched."""
    tokens = list(sys.argv[1:] if argv is None else argv)
    if tokens[:2] != ["docs", "create"]:
        return None
    rest, opts, want_help = tokens[2:], *_scan_options(tokens[2:])
    if want_help:
        return print_create_help(opts)
    if "--model" not in opts or not _unknown_flags(rest):
        return None
    return _merged_argv(_collect(rest, model_fields(opts), opts))


def _scan_options(rest: list[str]) -> tuple[dict[str, str], bool]:
    opts, want_help, i = {}, False, 0
    while i < len(rest):
        want_help = want_help or rest[i] in ("-h", "--help")
        i = _scan_one(rest, i, opts)
    return opts, want_help


def _scan_one(rest: list[str], i: int, opts: dict[str, str]) -> int:
    """Advance past one token, recording a known option's value when it has one."""
    base, eq, inline = rest[i].partition("=")
    if base not in VALUE_OPTS: return i + 1
    if eq: opts[base] = inline; return i + 1
    if i + 1 < len(rest): opts[base] = rest[i + 1]; return i + 2
    return i + 1


def _unknown_flags(rest: list[str]) -> list[str]:
    found, i = [], 0
    while i < len(rest):
        token = rest[i]
        if token.startswith("--") and token.partition("=")[0] not in KNOWN_OPTS:
            found.append(token)
        i = _scan_one(rest, i, {})
    return found


def _collect(rest: list[str], fields: list[Any], opts: dict[str, str]) -> dict[str, Any]:
    state: dict[str, Any] = {"kept": [], "payload": None, "values": {}}
    by_name = {f.name: f for f in fields}
    i = 0
    while i < len(rest):
        i = _collect_one(rest, i, state, by_name, opts)
    return state


def _collect_one(rest: list[str], i: int, state: dict[str, Any], by_name: dict[str, Any], opts: dict[str, str]) -> int:
    token = rest[i]
    if token.partition("=")[0] in VALUE_OPTS:
        return _keep_option(rest, i, state)
    if token.startswith("--") and token not in KNOWN_OPTS:
        return _collect_field(rest, i, state, by_name, opts)
    if state["payload"] is None and not token.startswith("-"):
        state["payload"], i = token, i + 1
        return i
    state["kept"].append(token)
    return i + 1


def _keep_option(rest: list[str], i: int, state: dict[str, Any]) -> int:
    state["kept"].append(rest[i])
    nxt = _scan_one(rest, i, {})
    if nxt > i + 1:
        state["kept"].append(rest[i + 1])
    return nxt


def _collect_field(rest: list[str], i: int, state: dict[str, Any], by_name: dict[str, Any], opts: dict[str, str]) -> int:
    field = field_for(rest[i], by_name, opts)
    raw, nxt = raw_value(rest, i, field, by_name)
    put_value(state, field, raw)
    return nxt


def _merged_argv(state: dict[str, Any]) -> list[str]:
    payload = _payload_of(state)
    payload.update(state["values"])
    return ["docs", "create", *state["kept"], yaml.safe_dump(payload, sort_keys=False, allow_unicode=True)]


def _payload_of(state: dict[str, Any]) -> dict[str, Any]:
    if state["payload"] is None:
        return {}
    from sldb.cli.commands.doc import DocCLI

    payload = DocCLI()._parse_payload(state["payload"])
    if not isinstance(payload, dict):
        raise SLDBError("docs create: payload must be an object to merge field flags over it")
    return payload
