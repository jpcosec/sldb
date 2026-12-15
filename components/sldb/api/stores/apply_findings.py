"""`sldb stores check --apply`: run what the policy answers to each finding.

`reindex` runs one `stores update` for the store once any finding asks for it; `hook:
<command>` runs the command with the finding as JSON on stdin, once per finding. An
absolute-path finding (`store/absolute-path`) has a built-in answer instead of the policy's:
the reference is rewritten to its relative or linked form, in one transaction. Nothing else
writes: `stores check` without `--apply` only reads.
"""

from __future__ import annotations

import json
import shlex
import subprocess
from pathlib import Path
from typing import Any

from sldb.api.stores.judge_findings import split_subject
from sldb.api.stores.policy import Policy
from sldb.core.finding import Finding


def apply_findings(findings: list[Finding], store_path: Path, pythonpath: str | None) -> list[dict[str, Any]]:
    """What ran, as `{finding, response, ok}`; a reindex is listed once."""
    from sldb.api.stores.scan_absolute_refs import CODE

    absolute = {finding.subject for finding in findings if finding.code == CODE}
    ran, reindex = _responses([f for f in findings if f.code != CODE], store_path)
    if absolute:
        ran.extend(_rewrite_absolute(absolute, store_path, pythonpath))
    if reindex:
        ran.append({"finding": "*", "subject": str(store_path), "response": "reindex", "ok": _reindex(store_path, pythonpath)})
    return ran


def _rewrite_absolute(subjects: set[str], store_path: Path, pythonpath: str | None) -> list[dict[str, Any]]:
    """The built-in answer to an absolute-path finding: rewrite its reference fields."""
    from sldb.api.stores.scan_absolute_refs import CODE
    from sldb.api.stores.rewrite_absolute_refs import rewrite_absolute_refs
    from sldb.store.layout import project_root

    try:
        rewritten = rewrite_absolute_refs(store_path, project_root(store_path), pythonpath, subjects=subjects)
    except Exception:  # noqa: BLE001 - reported as a failed response, not a crash of the check
        rewritten = []
    return [{"finding": CODE, "subject": item["subject"], "response": f"rewrite field '{item['field']}': {item['value']} -> {item['replacement']}", "ok": item["ok"]} for item in rewritten]


def _hook(command: str, finding: Finding, store_path: Path) -> bool:
    payload = json.dumps({**finding.as_dict(), "store": str(store_path)}, ensure_ascii=False)
    try:
        return subprocess.run(shlex.split(command), input=payload, text=True, cwd=store_path.parent, check=False).returncode == 0
    except OSError:
        return False


def _reindex(store_path: Path, pythonpath: str | None) -> bool:
    from sldb.api.stores.update_store_indexes import update_store_indexes

    try:
        update_store_indexes(store_path, pythonpath)
    except Exception:  # noqa: BLE001 - reported as a failed response, not a crash of the check
        return False
    return True


def _responses(findings: list[Finding], store_path: Path) -> tuple[list[dict[str, Any]], bool]:
    """`(hooks run, reindex wanted)`: each finding's response under the store's policy."""
    policy, ran, reindex = Policy.of_store(store_path), [], False
    for finding in findings:
        response = policy.response(finding.code, split_subject(finding.subject)[0])
        if response.startswith("hook:"):
            ran.append({"finding": finding.code, "subject": finding.subject, "response": response, "ok": _hook(response[5:].strip(), finding, store_path)})
        reindex = reindex or response == "reindex"
    return ran, reindex
