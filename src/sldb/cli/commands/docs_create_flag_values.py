"""Convert one `--<field> <value>` flag of `docs create` into a payload value, by field kind."""

from __future__ import annotations

from typing import Any

import yaml

from sldb.core.exceptions import SLDBError

VALUE_OPTS = {"--model", "-o", "--output", "--name", "--store", "--pythonpath"}
KNOWN_OPTS = VALUE_OPTS | {"--help", "-h"}
LIST_KINDS = {"stringlist", "enumlist", "list"}
_TRUE = {"true", "1", "yes", "y", "on"}
_FALSE = {"false", "0", "no", "n", "off"}


def field_for(token: str, by_name: dict[str, Any], opts: dict[str, str]) -> Any:
    """The field a flag names (`--semantic-tags` reads as `semantic_tags`), or an error."""
    flag = token.partition("=")[0][2:]
    field = by_name.get(flag.replace("-", "_"))
    if field is None:
        raise SLDBError(f"docs create: unknown field flag '--{flag}' for model '{opts.get('--model')}'. Its fields are: {', '.join(by_name)}")
    return field


def raw_value(rest: list[str], i: int, field: Any, by_name: dict[str, Any]) -> tuple[str | None, int]:
    """The flag's raw text (or `None` for a bare boolean flag) and the next token index."""
    if "=" in rest[i]:
        return rest[i].partition("=")[2], i + 1
    if i + 1 >= len(rest) or _starts_flag(rest[i + 1], by_name):
        if field.kind == "boolean":
            return None, i + 1
        raise SLDBError(f"docs create: flag '--{field.name}' needs a value")
    return rest[i + 1], i + 2


def _starts_flag(token: str, by_name: dict[str, Any]) -> bool:
    if not token.startswith("--"):
        return False
    base = token.partition("=")[0]
    return base in KNOWN_OPTS or base[2:].replace("-", "_") in by_name


def put_value(state: dict[str, Any], field: Any, raw: str | None) -> None:
    """Store one flag's value in the collected payload; list kinds accumulate repetitions."""
    if field.kind in LIST_KINDS:
        state["values"].setdefault(field.name, []).extend(flag_value(field, raw))
    else:
        state["values"][field.name] = flag_value(field, raw)


def flag_value(field: Any, raw: str | None) -> Any:
    """Convert raw flag text to the payload value its field kind calls for."""
    if raw is None: return True
    if field.kind == "boolean": return _bool_value(field, raw)
    if field.kind in LIST_KINDS: return _list_value(field, raw)
    if field.kind == "integer": return _number_value(field, raw, int)
    if field.kind == "number": return _number_value(field, raw, float)
    if field.kind in ("object", "unknown"): return _yaml_value(field, raw)
    return raw


def _bool_value(field: Any, raw: str) -> bool:
    if raw.strip().lower() in _TRUE:
        return True
    if raw.strip().lower() in _FALSE:
        return False
    raise SLDBError(f"docs create: flag '--{field.name}' expects a boolean, got {raw!r}")


def _number_value(field: Any, raw: str, cast: Any) -> Any:
    try:
        return cast(raw)
    except ValueError:
        raise SLDBError(f"docs create: flag '--{field.name}' expects a {field.kind}, got {raw!r}") from None


def _list_value(field: Any, raw: str) -> list[Any]:
    """One flag occurrence of a list field: a `[a, b]` text is the whole list, else one item."""
    if raw.lstrip().startswith("["):
        parsed = _yaml_value(field, raw)
        return parsed if isinstance(parsed, list) else [parsed]
    return [_yaml_value(field, raw)] if field.kind == "list" else [raw]


def _yaml_value(field: Any, raw: str) -> Any:
    try:
        return yaml.safe_load(raw)
    except yaml.YAMLError as e:
        raise SLDBError(f"docs create: flag '--{field.name}' could not parse {raw!r}: {e}") from e
