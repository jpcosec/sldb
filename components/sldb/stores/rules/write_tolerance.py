"""The findings a write tolerates (`rules_on_write`): a transaction may carry, per node, the
errors a document already had (`TransactionState.tolerate_findings`, registered by
`rewrite_references`); an error identical to one of them does not refuse the write, so a rewrite
is judged only on what it changes. Without a transaction nothing is tolerated.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any


def without_tolerated(errors: list[Any], tolerated: Iterable[Any]) -> list[Any]:
    """`errors` minus one occurrence per tolerated finding. Identity is (level, code, subject,
    what) — the problem stated — not the whole finding: the `document`/`fix` vary with the
    moment of the write (a text replacement untracks and re-tracks its document around the
    check that follows), and that is not a new error."""
    remaining = Counter(_identity(f) for f in tolerated)
    kept = []
    for finding in errors:
        if remaining[_identity(finding)]:
            remaining[_identity(finding)] -= 1
        else:
            kept.append(finding)
    return kept


def _identity(finding: Any) -> Any:
    return (finding.level, finding.code, finding.subject, finding.what) if hasattr(finding, "what") else finding


def transaction_tolerated(store_path: Path) -> Mapping[str, Iterable[Any]]:
    """The tolerated findings the transaction open over `store_path` carries, or none."""
    from sldb.stores.documents.transaction_state import active_state

    state = active_state(store_path)
    return state.tolerated_findings if state is not None else {}
