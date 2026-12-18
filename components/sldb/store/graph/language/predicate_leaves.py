"""The leaves of the language over one element: `(holds, seen)` for each atom kind.

A field is read by its exact key, else by dotted path (`where_lookup`, H9). An absent field
holds no comparison, membership or regex; `doc ~ "re"` reads the document's name, as the
`~` of `--where` always did. A comparison Python cannot make (`"a" < 1`) is false.
"""

from __future__ import annotations

import operator
from typing import Any

from sldb.store.actor import current_actor
from sldb.store.query_engine.where_lookup import _ABSENT, _lookup

_COMPARE = {"=": operator.eq, "!=": operator.ne, "<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}
_SIZED = (str, list, dict, tuple, set)


def leaf_value(kind: str, args: tuple, item: dict, ctx: dict) -> tuple[bool, dict[str, Any]]:
    """Whether one atom holds on `item`, and the fields it read."""
    return _LEAVES[kind](args, item, ctx)


def lookup(payload: dict, field: str) -> Any:
    """A field by exact key, else by dotted path; `_ABSENT` when there is none."""
    return payload[field] if field in payload else _lookup(payload, field, _ABSENT)


def compare(left: Any, op: str, right: Any) -> bool:
    """One comparison; false when either side is absent or Python cannot compare them."""
    try:
        return left is not _ABSENT and right is not _ABSENT and bool(_COMPARE[op](left, right))
    except TypeError:
        return False


def _actor_term(_term: tuple, _ctx: dict) -> tuple[Any, dict[str, Any]]:
    actor = current_actor()
    return actor, {"actor()": actor}


_CONSTANT_TERMS = {"literal": lambda term, _ctx: (term[1], {}), "subst": lambda term, ctx: (ctx["subst"][term[1]], {}), "actor": _actor_term}


def _last(field: str, item: dict) -> tuple[Any, dict[str, Any]]:
    """`last(field)`: the last element of a list field, or absent."""
    values = lookup(item["payload"], field)
    value = values[-1] if isinstance(values, (list, tuple)) and values else _ABSENT
    return value, {f"last({field})": None if value is _ABSENT else value}


def resolve(term: tuple, item: dict, ctx: dict) -> tuple[Any, dict[str, Any]]:
    """A term's value and the `seen` entry it adds."""
    if term[0] in _CONSTANT_TERMS:
        return _CONSTANT_TERMS[term[0]](term, ctx)
    if term[0] == "last":
        return _last(term[1], item)
    value = lookup(item["payload"], term[1])
    return value, {term[1]: None if value is _ABSENT else value}


def _has(args: tuple, item: dict, ctx: dict) -> tuple[bool, dict[str, Any]]:
    value, seen = resolve(("field", args[0]), item, ctx)
    return value is not _ABSENT and value is not None and value != "", seen


def _nonempty(args: tuple, item: dict, ctx: dict) -> tuple[bool, dict[str, Any]]:
    value, seen = resolve(("field", args[0]), item, ctx)
    empty = isinstance(value, _SIZED) and len(value) == 0
    return value is not _ABSENT and value is not None and not empty, seen


def _model(args: tuple, item: dict, ctx: dict) -> tuple[bool, dict[str, Any]]:
    model = item.get("model")
    return model is not None and (model == args[0] or args[0] in item.get("base_models", ())), {"model": model}


def _model_tag(args: tuple, item: dict, ctx: dict) -> tuple[bool, dict[str, Any]]:
    """The model's own tags meet the scope of the asked tag (itself, what descends, equivalents)."""
    view, model = ctx["view"], item.get("model")
    tags = sorted(view["model_tags"](model)) if model is not None else []
    return bool(set(tags) & view["tag_scope"](args[0])), {"model": model, "model_tags": tags}


def _in(args: tuple, item: dict, ctx: dict) -> tuple[bool, dict[str, Any]]:
    (left, left_seen), (right, right_seen) = resolve(args[0], item, ctx), resolve(args[1], item, ctx)
    try:
        holds = left is not _ABSENT and isinstance(right, (list, str)) and left in right
    except TypeError:
        holds = False
    return bool(holds), {**left_seen, **right_seen}


def _regex(args: tuple, item: dict, ctx: dict) -> tuple[bool, dict[str, Any]]:
    if args[0] == ("field", "doc"):
        return args[1].search(item.get("name") or "") is not None, {"doc": item.get("name")}
    value, seen = resolve(args[0], item, ctx)
    return value is not _ABSENT and value is not None and args[1].search(str(value)) is not None, seen


def _cmp(args: tuple, item: dict, ctx: dict) -> tuple[bool, dict[str, Any]]:
    (left, left_seen), (right, right_seen) = resolve(args[0], item, ctx), resolve(args[2], item, ctx)
    return compare(left, args[1], right), {**left_seen, **right_seen}


_LEAVES = {"has": _has, "nonempty": _nonempty, "model": _model, "model_tag": _model_tag, "in": _in, "regex": _regex, "cmp": _cmp}
