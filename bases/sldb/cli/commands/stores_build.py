"""`sldb stores declare` and `sldb stores build`: the store rebuilt from what it declares.

`declare` writes `.sldb/store.yaml` from the current index (once, to adopt the layout). `build`
makes the store match the declaration: links, models, predicates, generators (such as
`selfdoc python-sync`), the tracked files, then the indexes. `build --check` does it in a
scratch copy of the sources and fails when that copy is not a valid store, or when what it
tracks differs from the local store. `--keep DIR` leaves that copy in DIR.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from sldb.stores.build_store import build_store as api_build_store
from sldb.stores.ensure_merge_driver import ensure_merge_driver
from sldb.stores.declare_store import declare_store
from sldb.stores.store_declaration import save_declaration
from sldb.stores.declared_store import declared_store
from sldb.cli.commands.stores_build_generators import run_generators
from sldb.cli.commands.stores_link_alert import link_missing_what
from sldb.cli.output_format import emit
from sldb.stores.store_context import get_store_context
from sldb.core.finding import alert


def model_missing_what(model: dict[str, str]) -> str:
    """The `build/model-missing` alert text: it names the declared `model_ref`."""
    return f"declared model_ref {model['model_ref']} cannot be imported; the build goes on without it"


def model_missing_alert(model: dict[str, str]) -> dict:
    """The `build/model-missing` finding for one declared model that no longer imports."""
    return alert("build/model-missing", model["name"], model_missing_what(model), "remove it from the declaration (`sldb models remove`) or restore the model class").as_dict()


def declare_command(args: Any) -> int:
    store, root = get_store_context(args.store, mode="readonly")
    declaration = declare_store(store, root)
    if args.write:
        print(f"Wrote {save_declaration(store, declaration)}")
        return 0
    emit(declaration.model_dump(), "yaml", "")
    return 0


def build_store(store: Path, root: Path, pythonpath: str | None = None) -> dict[str, Any]:
    """`sldb.api.build_store` with the CLI's generators; `root` is the store's project
    (kept for the callers that pass it: `stores build --check`)."""
    return api_build_store(store, apply=True, generate=run_generators, pythonpath=pythonpath)


def build_command(args: Any) -> int:
    if getattr(args, "keep", None) and not args.check:
        return _keep_without_check()
    if args.check:
        from sldb.cli.commands.stores_build_check_command import check_command
        return check_command(args)
    return _build_in_place(args)


def _keep_without_check() -> int:
    print("Error: --keep only works with --check", file=sys.stderr)
    return 2


def _build_in_place(args: Any) -> int:
    store, root = declared_store(args.store)
    report = build_store(store, root, getattr(args, "pythonpath", None))
    ensure_merge_driver(store)
    emit(report, args.format, _summary(report))
    return 1 if report["undeclared"] or report["missing"] or report["include_conflicts"] or report.get("rule_errors") else 0


def _summary(report: dict[str, Any]) -> str:
    counts = ", ".join(f"{k}: {len(v)}" for k, v in report.items() if isinstance(v, list) and k not in ("links_missing", "models_missing", "include_conflicts", "rule_errors"))
    flagged = "".join(f"\n{key}: " + ", ".join(report[key]) for key in ("undeclared", "missing", "pruned") if report.get(key))
    absent = "".join(f"\nalert: [build/link-missing] {link['name']}: {link_missing_what(link)}" for link in report.get("links_missing", []))
    absent += "".join(f"\nalert: [build/model-missing] {model['name']}: {model_missing_what(model)}" for model in report.get("models_missing", []))
    conflicts = "".join(f"\nerror: [{c['code']}] {c['subject']}: {c['what']}" for c in report["include_conflicts"])
    rules = "".join(f"\nerror: [{f['code']}] {f['subject']}: {f['what']}" for f in report.get("rule_errors", []))
    return f"built: {counts}{flagged}{conflicts}{rules}{absent}"
