"""The `on_write` rules run once over the files a build tracked for the first time, after the
index is whole (`build_store`)."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def _has_any_rule(store_path: Path) -> bool:
    """Whether any `on_write` rule can fire: a RuleDoc, or the tag namespaces' own rules."""
    from sldb.stores.rules.builtin_tag_rules import tag_rules
    from sldb.stores.rules.rules_on_transition import has_rules

    return bool(has_rules(store_path) or tag_rules(store_path))


def new_rule_errors(store_path: Path, root: Path, new_paths: list[str]) -> list[dict[str, Any]]:
    """Run `on_write` rules once over newly tracked files after the index is whole."""
    from sldb.stores.rules.rules_on_write import check_on_write_batch
    from sldb.stores.declared_includes import tracked_rows

    if not new_paths or not _has_any_rule(store_path):
        return []
    rows = [row for row in tracked_rows(store_path, root) if row[1] in set(new_paths)]
    items = [item for row in rows if (item := _rule_item(store_path, root, *row)) is not None]
    return _on_write_findings(store_path, items, check_on_write_batch)


def _on_write_findings(store_path: Path, items: list, check: Any) -> list[dict[str, Any]]:
    """The findings the `on_write` rules raise over `items`, as dicts; none when they all pass."""
    from sldb.core.exceptions import SLDBRuleViolationError

    try:
        check(store_path, items)
    except SLDBRuleViolationError as exc:
        return [f.as_dict() for f in exc.findings]
    return []


def _rule_item(store_path: Path, root: Path, model: str, rel_path: str, name: str) -> tuple[Any, str, Any] | None:
    """`(model type, Model:name, payload)` of a tracked file; None when its text does not extract."""
    from sldb.stores.schema.model_registry.load_registered_model import load_registered_model
    from sldb.runtime.validation import extract_model_data
    from sldb.store.source_read import read_source_text

    m_type = load_registered_model(store_path, model, str(root)).model_type
    try:
        return m_type, f"{model}:{name}", extract_model_data(m_type, read_source_text(root / rel_path))
    except Exception:  # noqa: BLE001 - a file that does not extract is reported by `stores check`
        return None
