"""EvidenceDoc is the generic root of the evidence family.

A synthetic consumer model inherits from it, registers alongside it (the root
registered with zero documents), admits documents of its own, and is reached
by a RuleDoc whose subject is `model <= EvidenceDoc` through `base_models`.
The hashed fields follow the convention of
docs/architecture/evidence-model-family.md §4.4: `<what>_sha256` and
`head_commit`.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

import sldb.api as api
from sldb.models.evidence_doc import EvidenceDoc

MODULE = "evidence_synthetic_models"
MODELS = '''from pydantic import Field
from sldb.models.evidence_doc import EvidenceDoc


class SyntheticProofDoc(EvidenceDoc):
    __template__ = """---
subject: ⸢rev•subject⸥
started_at: ⸢rev•started_at⸥
ended_at: ⸢rev•ended_at⸥
output_sha256: ⸢rev•output_sha256⸥
head_commit: ⸢rev•head_commit⸥
command: ⸢rev•command⸥
---

# ⸢rev•title⸥
"""
    command: str = Field(default="", description="The command the synthetic proof ran.")
'''
SHA256 = "a" * 64


def test_hashed_fields_follow_the_convention() -> None:
    doc = EvidenceDoc(title="t", output_sha256=SHA256, head_commit="abc1234")
    assert doc.output_sha256 == SHA256 and doc.head_commit == "abc1234"
    with pytest.raises(ValidationError):
        EvidenceDoc(title="t", output_sha256="not-a-hash")
    with pytest.raises(ValidationError):
        EvidenceDoc(title="t", head_commit="xyz")


@pytest.fixture
def world(tmp_path: Path):
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    root = tmp_path / "world"
    root.mkdir()
    store = api.init_store(root).store_path
    # The root registers with zero documents of its own.
    api.add_model(store, "sldb.models.evidence_doc:EvidenceDoc", str(tmp_path))
    api.add_model(store, f"{MODULE}:SyntheticProofDoc", str(tmp_path))
    api.add_model(store, "sldb.models.rule_doc:RuleDoc", str(tmp_path))
    api.init_relations(store, str(tmp_path))
    try:
        yield root, store, str(tmp_path)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)


def test_a_rule_on_evidence_doc_reaches_a_submodel(world) -> None:
    root, store, py = world
    # The root admits documents of its own.
    api.create_document(
        store, "EvidenceDoc", root / "loose.md",
        {"title": "loose", "output_sha256": SHA256}, "loose", py,
    )
    api.create_document(
        store, "SyntheticProofDoc", root / "proof.md",
        {"title": "proof", "subject": "doc:EvidenceDoc:loose", "command": "pytest -q"},
        "proof", py,
    )
    api.create_document(
        store, "RuleDoc", root / "rules" / "hashed.md",
        {
            "title": "hashed",
            "subject": "model <= EvidenceDoc",
            "condition": "nonempty(output_sha256)",
            "severity": "error",
            "moment": "on_check",
        },
        "hashed", py,
    )
    findings = api.rules_check(store, None, py)
    # The root's own document carries a hash and passes; the synthetic submodel
    # is reached through base_models and reported for lacking one.
    assert [(f.code, f.subject) for f in findings] == [
        ("rules/hashed", "SyntheticProofDoc:proof")
    ]
