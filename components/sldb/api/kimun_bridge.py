"""Layer 3 API: live SLDB <-> Kimun workspace bridge using `KimunResidentClient`.

Discovers Kimun packages (`kimun/packages/**/pkg.edn`) across sibling repositories,
writes deterministic `kimun.lock.edn` lockfiles, and queries a live workspace via the
warm Unix-socket Kimun resident. Uses only Layer -1 `sldb.ports.kimun_resident` + stdlib.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from sldb.api.kimun_lock import PackageLockEntry, discover_workspace_packages, read_pkg_manifest_meta, write_kimun_lock
from sldb.ports.kimun_resident import KimunResidentClient

__all__ = ["KimunWorkspaceBridge", "PackageLockEntry", "discover_workspace_packages", "read_pkg_manifest_meta", "write_kimun_lock"]

class KimunWorkspaceBridge:
    """High-level read-only / session bridge over a Kimun workspace and its locked packages."""

    def __init__(
        self,
        workspace_root: Path | str,
        *,
        kimun_bin: str | None = None,
        env: Mapping[str, str] | None = None,
        idle_ms: int = 300_000,
    ) -> None:
        self.root = os.path.realpath(os.path.abspath(os.fspath(workspace_root)))
        self.client = KimunResidentClient(
            self.root,
            kimun_bin=kimun_bin,
            env=env,
            idle_ms=idle_ms,
        )

    def __enter__(self) -> KimunWorkspaceBridge:
        return self

    def __exit__(self, _exc_type: Any, _exc: Any, _tb: Any) -> None:
        self.stop()

    def stop(self) -> bool:
        """Stop the underlying warm resident process cleanly."""
        return self.client.stop()

    def pkg_check(self) -> dict[str, Any]:
        """Run `kimun pkg check` for the workspace."""
        return self.client.pkg_check()

    def declare_read(self, *, declared_only: bool = False) -> dict[str, Any]:
        """Run `kimun declare read --format json` across project and locked packages."""
        return self.client.declare_read(declared_only=declared_only)

    def summary(self) -> dict[str, Any]:
        """Return `{:relations :propositions :types :plugins :commands ...}` from Kimun memory DB."""
        return self.client.eval_expr("(summary)", memory=True, read_only=True)

    def query_propositions(
        self,
        *,
        r: str | None = None,
        a: Any = None,
        b: Any = None,
    ) -> list[dict[str, Any]]:
        """Query propositions via Kimun's `(q {...})` DSL in read-only memory mode."""
        parts: list[str] = []
        if r is not None:
            parts.append(f':r "{r}"')
        if a is not None:
            parts.append(f":a {a}")
        if b is not None:
            parts.append(f":b {b}")
        qmap = "{" + " ".join(parts) + "}"
        return self.client.eval_expr(f"(q {qmap})", memory=True, read_only=True)

    def view_data(self, spec_or_name: str) -> dict[str, Any]:
        """Execute `(view-data ...)` with a named view string or EDN spec string."""
        if spec_or_name.lstrip().startswith("{"):
            expr = f"(view-data {spec_or_name})"
        else:
            escaped = spec_or_name.replace("\\", "\\\\").replace('"', '\\"')
            expr = f'(view-data "{escaped}")'
        return self.client.eval_expr(expr, memory=True, read_only=True)

    def sections_find(self, pattern: str) -> list[dict[str, Any]]:
        """Search workspace Markdown sections via Kimun `(sections-find ...)`."""
        escaped = pattern.replace("\\", "\\\\").replace('"', '\\"')
        return self.client.eval_expr(f'(sections-find "{escaped}")', memory=True, read_only=True)

    def corpus_rank(self, query: str, *, limit: int = 10) -> list[dict[str, Any]]:
        """Rank corpus documents with Kimun BM25+graph search `(corpus-rank ...)`."""
        escaped = query.replace("\\", "\\\\").replace('"', '\\"')
        return self.client.eval_expr(
            f'(corpus-rank "{escaped}" {{:limit {int(limit)}}})',
            memory=True,
            read_only=True,
        )
