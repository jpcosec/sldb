"""Findings as the envelope rows the primitives answer: one finding, and the store's."""

from __future__ import annotations

from typing import Any
import sldb.api as api


def finding_row(finding: Any) -> dict[str, Any]:
    raw = finding.as_dict() if hasattr(finding, "as_dict") else dict(finding)
    return {"code": raw.get("code", ""), "severity": raw.get("level", "error"), "subject": raw.get("subject", ""), "message": raw.get("what") or raw.get("message", ""), "expected": raw.get("fix")}


def store_findings(ctx: Any) -> list[dict[str, Any]]:
    report = api.check_store(ctx.store_path, ctx.project_root)
    out = [{"code": "store/error", "severity": "error", "subject": "store", "message": str(e)} for e in report.get("errors", [])]
    out += [{"code": "store/alert", "severity": "alert", "subject": "store", "message": str(a)} for a in report.get("alerts", [])]
    return out
