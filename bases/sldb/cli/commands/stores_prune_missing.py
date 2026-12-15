"""`sldb stores prune-missing [--apply]`: report (or remove) the `include.paths` entries
of `.sldb/store.yaml` whose file is gone (`sldb.api.prune_missing_includes`)."""

from __future__ import annotations

from typing import Any

from sldb.api.stores.prune_missing_includes import prune_missing_includes
from sldb.cli.output_format import emit


def prune_missing_command(args: Any) -> int:
    report = prune_missing_includes(args.store, apply=args.apply)
    verb = "pruned" if report["applied"] else "prune pending"
    text = f"{verb}: {len(report['pruned'])}" + (f"\n" + "\n".join(report["pruned"]) if report["pruned"] else "")
    emit(report, args.format, text)
    return 0
