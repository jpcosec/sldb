"""EvidenceDoc: the generic root of the evidence family.

A minimal document that records that something happened: what it is about
(`subject`, a `doc:` anchor pinned on save), when it started and ended, the
hash of its output (`<what>_sha256`, the naming convention of
docs/architecture/evidence-model-family.md §4.4) and the commit it ran at
(`head_commit`). Consumer models inherit from it by `base_models`, so the
family is queryable and ruled on as `model <= EvidenceDoc`; this root has no
submodels of its own here and admits documents of its own (a loose proof is
an EvidenceDoc as-is). Registering it with zero documents is what lets a
RuleDoc name the family.
"""

from __future__ import annotations

from pydantic import Field

from sldb.models.structured_doc import StructuredNLDoc

SHA256_PATTERN = r"^([0-9a-f]{64})?$"
HEAD_COMMIT_PATTERN = r"^([0-9a-f]{7,40})?$"


class EvidenceDoc(StructuredNLDoc):
    """One recorded piece of evidence: the document it proves, when it ran, the
    hash of what it produced and the commit it ran at. Root of the evidence
    family: submodels in a consumer store inherit these fields and validators."""

    __semantics__ = {"type": ["evidence"]}
    __doc_anchors__ = ["subject"]
    __template__ = """---
subject: ⸢rev•subject⸥
started_at: ⸢rev•started_at⸥
ended_at: ⸢rev•ended_at⸥
output_sha256: ⸢rev•output_sha256⸥
head_commit: ⸢rev•head_commit⸥
---

# ⸢rev•title⸥
""".strip()

    title: str = Field(description="Evidence title shown as the H1 heading.")
    subject: str = Field(
        default="",
        description="The document this evidence is about, as `doc:<Model>:<name>`, pinned to its contract hash on save; empty when it proves nothing in particular.",
    )
    started_at: str = Field(
        default="",
        description="When the recorded run started, as written by whoever recorded it (empty while unknown).",
    )
    ended_at: str = Field(
        default="",
        description="When the recorded run ended; empty while it has not ended.",
    )
    output_sha256: str = Field(
        default="",
        pattern=SHA256_PATTERN,
        description="SHA-256 (64 lowercase hex) of the output this evidence records; empty when there is no output to hash.",
    )
    head_commit: str = Field(
        default="",
        pattern=HEAD_COMMIT_PATTERN,
        description="Git commit (7 to 40 lowercase hex) the recorded run ran at; empty when not tied to a commit.",
    )
