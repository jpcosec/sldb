"""`python -m sldb_bench` (with `PYTHONPATH=src:tools`): copy the desks, measure every operation
cold and warm, report.

A development tool, not an operation of sldb: it was `sldb bench` until 2026-11-30
(docs/spec/mecanismos/borrar-y-unificar.md). The benchmark modules are imported inside the
handler so the startup of the sldb under measure does not pay for them.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from sldb_bench.operations import ALL_OPS, DEFAULT_OPS

_EPILOG = """Each --desk's working tree is copied (without .sldb_cache) into WORKDIR/NAME; the
source is only read. Cold: .sldb_cache of the copy and WORKDIR/xdg (the XDG_CACHE_HOME of
every child) are deleted before each measured run. Warm: one unmeasured run first (for build-check, a stores update).
sldb runs from the sldb running this command; deskops runs as installed, as a consumer.

Example:
  PYTHONPATH=src:tools python -m sldb_bench --desk sldb=../sldb --desk deskops=../deskops --output bench.json
  flock LOCK PYTHONPATH=src:tools python -m sldb_bench --desk sldb=. --ops build-check --output build.json"""


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="python -m sldb_bench", description="Measure sldb and deskops speed on desk copies, cold and warm.",
                                epilog=_EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--desk", action="append", required=True, metavar="NAME=PATH", help="Desk to copy and measure; repeatable.")
    p.add_argument("--ops", help=f"Comma list from: {', '.join(ALL_OPS)}. Default: {', '.join(DEFAULT_OPS)}.")
    p.add_argument("--modes", default="cold,warm", help="cold, warm or both (default: cold,warm).")
    p.add_argument("--repeat", type=int, default=1, help="Measured runs per operation and mode (default 1).")
    p.add_argument("--timeout", type=float, default=7200.0, help="Seconds before one run is killed (default 7200).")
    _add_places(p)
    return p


def _add_places(p: argparse.ArgumentParser) -> None:
    p.add_argument("--touch", action="append", metavar="NAME=PATH", help="Document changed by update-one (default: first tracked .md).")
    p.add_argument("--sibling", action="append", metavar="NAME=PATH", help="Copied beside the desks for relative store links, not measured.")
    p.add_argument("--workdir", help="Where the copies go (default: $TMPDIR/sldb-bench); deleted at the end.")
    p.add_argument("--keep", action="store_true", help="Keep the work directory.")
    p.add_argument("--deskops", help="deskops executable (default: the one on PATH).")
    p.add_argument("--output", help="Write the JSON result to this file.")
    p.add_argument("--format", choices=("text", "json"), default="text", help="stdout: table (text) or the JSON.")



class BenchCLI:
    """Handler of `sldb bench`."""

    def run(self, args: Any) -> int:
        from sldb_bench.config import BenchConfig
        from sldb_bench.desks import claim_workdir, release_workdir
        config = BenchConfig.from_args(args)
        claim_workdir(config.workdir)
        try:
            payload = self._measure(config)
        finally:
            if not config.keep:
                release_workdir(config.workdir, [*config.desks, *config.siblings])
        return self._emit(payload, args)

    def _measure(self, config: Any) -> dict:
        from sldb_bench.desks import copy_desk
        from sldb_bench.meta import bench_meta
        from sldb_bench.report import summarize
        from sldb_bench.runner import BenchRunner
        copies = {name: copy_desk(src, config.workdir, name) for name, src in {**config.siblings, **config.desks}.items()}
        meta, runner = bench_meta({**config.siblings, **config.desks}, config.deskops), BenchRunner(config, {n: copies[n] for n in config.desks})
        results = runner.run()
        meta["touched"] = {d: str(p.relative_to(copies[d])) if p else None for d, p in runner.touched.items()}
        meta["protocol"] = {"ops": list(config.ops), "modes": list(config.modes), "repeat": config.repeat, "workdir": str(config.workdir)}
        return {"meta": meta, "summary": summarize(results), "results": results}

    def _emit(self, payload: dict, args: Any) -> int:
        import json
        from sldb_bench.report import table, write_json
        if args.output:
            write_json(payload, Path(args.output))
        print(json.dumps(payload, indent=2, ensure_ascii=False) if args.format == "json" else table(payload["summary"]))
        return 0


def main(argv: list[str] | None = None) -> int:
    return BenchCLI().run(build_parser().parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
