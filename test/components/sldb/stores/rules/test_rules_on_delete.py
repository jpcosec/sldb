"""`on_delete` (pedido C4 de deskops): a rule refuses to untrack or delete a document others depend on.

Item b depends on item a; the rule says no item is removed while another names it in
`depends_on`. Deleting a is refused and its file stays; once b is gone, a goes too. An alert
rule lets the delete through and returns its alert.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.core.exceptions import SLDBRuleViolationError

MODULE = "sldb_on_delete_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class ItemDoc(StructuredNLDoc):
    __references__ = ["depends_on"]
    __template__ = "---\\ndepends_on: ⸢rev•depends_on⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    depends_on: str = Field(default="", description="The item this one depends on.")
'''
UNUSED = {"title": "unused", "subject": "model <= ItemDoc", "condition": "count(^depends_on: has(title)) = 0", "severity": "error", "moment": "on_delete"}


@pytest.fixture
def store(tmp_path: Path):
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        (tmp_path / "repo").mkdir()
        sp = api.init_store(tmp_path / "repo").store_path
        api.add_model(sp, f"{MODULE}:ItemDoc", str(tmp_path))
        api.add_model(sp, "sldb.models.rule_doc:RuleDoc", str(tmp_path))
        for name, payload in (("a", {"title": "a"}), ("b", {"title": "b", "depends_on": "ItemDoc:a"})):
            api.create_document(sp, "ItemDoc", sp.parent / f"{name}.md", payload, name, str(tmp_path))
        yield sp
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)


def _rule(sp: Path, fields: dict) -> None:
    api.create_document(sp, "RuleDoc", sp.parent / "rules" / f"{fields['title']}.md", fields, fields["title"])


def test_a_document_another_depends_on_is_not_deleted(store: Path) -> None:
    _rule(store, UNUSED)
    with pytest.raises(SLDBRuleViolationError, match="unused"):
        api.delete_document(store, "a")
    assert (store.parent / "a.md").exists()
    with pytest.raises(SLDBRuleViolationError):
        api.untrack_document(store, "a")
    assert api.delete_document(store, "b").alerts == []
    api.delete_document(store, "a")
    assert not (store.parent / "a.md").exists()


def test_an_alert_rule_lets_the_delete_through_and_returns_the_alert(store: Path) -> None:
    _rule(store, {**UNUSED, "severity": "alert"})
    deleted = api.delete_document(store, "a")
    assert [alert["code"] for alert in deleted.alerts] == ["rules/unused"]
    assert not (store.parent / "a.md").exists()


def test_on_delete_rules_do_not_run_in_rules_check(store: Path) -> None:
    _rule(store, UNUSED)
    assert [f for f in api.rules_check(store) if f.code.startswith("rules/")] == []
