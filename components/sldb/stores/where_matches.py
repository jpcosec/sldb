"""`where_matches`: whether a `where` predicate holds on one plain payload."""

from __future__ import annotations

from typing import Any

from sldb.store.graph.language.predicate_documents import payload_holds


def where_matches(expression: str, payload: dict[str, Any], subject: dict[str, Any] | None = None) -> bool:
    """Whether a predicate holds on `payload` (the language of `sldb find --where`).

    Args:
        expression: A predicate of `docs/architecture/rules-language.md`: `has(f)`,
            `nonempty(f)`, `"x" in f`, `f ~ "re"`, `f = "s"`, `f >= 3`, `and`/`or`/`not`,
            parentheses...; empty always holds. Paths reach nothing: a payload has no graph.
        payload: The fields the predicate reads; need not belong to a tracked document.
        subject: Fills `{field}` placeholders (default: `payload`). A placeholder the subject
            lacks, or holds as a list or dict, makes the expression not hold.

    Raises:
        WherePredicateError: The expression does not parse.
    """
    return payload_holds(expression, payload, subject)
