"""`sldb stores check`: the store's errors and alerts (docs/architecture/anchoring.md, §4).

Exit 1 only on an error. Alerts print by every route (`sldb.cli.alert_sink`): a line each in
text, `--quiet` included (after its verdict line, which is unchanged), and `errors`/`alerts` in the JSON, whose other keys are unchanged
(deskops reads them).
"""

from __future__ import annotations
import json
from typing import Any
from sldb.cli import alert_sink
from sldb.api.stores.store_context import get_store_context
from sldb.cli.commands.store_check_apply import exit_after_apply

__all__ = ["check_store", "diag_payload"]
from sldb.cli.commands.store_check_output import diag_payload, print_verdict


def check_store(args: Any) -> int:
    sp, root = get_store_context(args.store, mode="readonly")
    if _unbuilt(sp, args.format):
        return 1
    res, findings = _diagnose(sp, root, args)
    print_verdict(res, findings, args.format, getattr(args, "quiet", False))
    return exit_after_apply(findings, sp, args)


def _diagnose(sp: Any, root: Any, args: Any) -> tuple[Any, list]:
    """The diagnosis and its findings, scoped to `--model` when given.

    Filtering happens after computing the report, without changing the diagnosis: only findings
    whose subject is one of those models or one of its documents are reported (and judged by the
    exit code / `--apply`); the diagnosis shown is scoped to them too."""
    from sldb.api.stores.store_check import all_findings, derived_prefixes
    from sldb.store.diagnostics import diagnose_store
    from sldb.schema.model_registry.model_reference import resolve_model_ref
    res = diagnose_store(sp, resolve_model_ref, root, pythonpath=args.pythonpath, derived=derived_prefixes(sp))
    findings = all_findings(res, sp, root, args.pythonpath)
    return _scoped(res, findings, getattr(args, "model", None) or None)


def _scoped(res: Any, findings: list, models: list[str] | None) -> tuple[Any, list]:
    if not models:
        return res, findings
    return _only_models(res, models), _for_models(findings, models)


def _for_models(findings: list, models: list[str]) -> list:
    wanted = set(models)
    return [f for f in findings if f.subject in wanted or any(f.subject.startswith(f"{m}:") for m in wanted)]


def _only_models(res: Any, models: list[str]) -> Any:
    """The diagnosis scoped to `models` for display: the root hash signs every model, so it is
    not attributable to the filtered ones and does not appear in a filtered report."""
    from copy import copy

    scoped = copy(res)
    scoped.models = [m for m in res.models if m.name in set(models)]
    scoped.root_ok = True
    return scoped


def _unbuilt(sp: Any, fmt: str) -> bool:
    """A declared store with no index cannot be diagnosed: say so, as the error it is."""
    from sldb.api.stores.store_surroundings import unbuilt
    from sldb.store.layout import store_exists

    found = None if store_exists(sp) else unbuilt(sp)
    if found:
        print(json.dumps({"valid": False, "errors": [found.as_dict()], "alerts": [], "models": []}) if fmt in ("json", "yaml") else "FAIL: store integrity — the store is not built")
        alert_sink.report([found], text=fmt not in ("json", "yaml"))
    return found is not None


