"""Domain error raised when a write breaks a rule of severity `error` (GO08, rules.md §8)."""

from __future__ import annotations

from typing import Any

from .sldb_validation_error import SLDBValidationError


def _finding_dict(finding: Any) -> dict[str, Any]:
    """The `details` form of one finding: its dict, or its code/what when it has none."""
    if hasattr(finding, "as_dict"):
        return finding.as_dict()
    return {"code": getattr(finding, "code", ""), "what": getattr(finding, "what", str(finding))}


class SLDBRuleViolationError(SLDBValidationError):
    """A write refused by its `on_write` rules: nothing was written.

    A rule refusal (a RuleDoc, or the built-in tag family) is a validation refusal, so this is
    also an `SLDBValidationError`: whoever consumes `sldb.api` catches that one class for every
    validation rejection. `findings` are the error `Finding`s, ordered by the export id of their
    RuleDoc, and the same findings are the `details`; the message has one line per finding,
    `<code>: <what>`. In the envelope it is `rules/violation`, exit 1.
    """

    def __init__(self, findings: list[Any]) -> None:
        self.findings = list(findings)
        message = "\n".join(f"{f.code}: {f.what}" for f in self.findings)
        super().__init__(message, {"findings": [_finding_dict(f) for f in self.findings]})
