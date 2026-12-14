"""Printing a store diagnosis and building the `stores check` JSON/YAML payload."""

from __future__ import annotations

import json
from typing import Any

from sldb.api.stores.store_check_summary import model_payloads
from sldb.cli import alert_sink
from sldb.cli.commands.store_check_report import print_report
from sldb.core.finding import split


def print_verdict(res: Any, findings: list, fmt: str, quiet: bool) -> None:
    """The PASS/FAIL line (or the formatted payload), the findings, and every alert route."""
    if fmt in ("json", "yaml"):
        _print_formatted_diag(res, fmt, findings)
        alert_sink.report(findings, text=False)
        return
    ok = not split(findings)[0]
    print(f"{'PASS' if ok else 'FAIL'}: store integrity" if quiet else res.summary(ok, alert_sink.tally(findings)))
    if not quiet:
        print_report(res)
    alert_sink.report(findings)


def _print_formatted_diag(res: Any, fmt: str, findings: list) -> None:
    payload = diag_payload(res, findings)
    if fmt == "json":
        print(json.dumps(payload))
    else:
        import yaml
        print(yaml.dump(payload, allow_unicode=True, sort_keys=False))


def diag_payload(res: Any, findings: list | None = None) -> dict[str, Any]:
    """The payload `sldb stores check --format json` prints, for callers outside the CLI (the server).

    `hash_a_ok`/`hash_*_ok` stay: deskops reads this shape (deskops/workspace.py) and the
    store's own persisted keys are letters. `valid` is "no error"."""
    errors, alerts = split(findings if findings is not None else [])
    ok = not errors if findings is not None else res.is_valid
    verdict = {"valid": ok, "summary": res.summary(ok, alert_sink.tally(errors + alerts)), "hash_a_ok": res.root_ok, "root_ok": res.root_ok}
    listed = {"errors": [f.as_dict() for f in errors], "alerts": [f.as_dict() for f in alerts]}
    return {**verdict, **_build_finding_counts(res), **listed, "models": model_payloads(res)}


def _build_finding_counts(res: Any) -> dict[str, Any]:
    """The findings behind the verdict, by category."""
    return {
        "damaged": len(res.damaged_documents),
        "reformatted": len(res.reformatted_documents),
        "roster_only": [m.name for m in res.roster_only_models],
        "moved_contracts": [m.name for m in res.moved_contracts],
    }
