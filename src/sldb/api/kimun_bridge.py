"""Layer 3 API: live SLDB <-> Kimun workspace bridge using `KimunResidentClient`.

Discovers Kimun packages (`kimun/packages/**/pkg.edn`) across sibling repositories,
writes deterministic `kimun.lock.edn` lockfiles, and queries a live workspace via the
warm Unix-socket Kimun resident. Uses only Layer -1 `sldb.ports.kimun_resident` + stdlib.
"""

from __future__ import annotations

import os
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sldb.ports.kimun_resident import KimunResidentClient

_ID_RE = re.compile(r":id\s+([^\s,}\]]+)")
_SHA_RE = re.compile(r':sha256\s+"([0-9a-f]{64})"')


@dataclass(frozen=True)
class PackageLockEntry:
    """Pinned Kimun package entry suitable for writing to `kimun.lock.edn`."""

    id: str
    path: Path
    sha256: str | None = None

    def to_edn(self) -> str:
        """Render this lock entry as one EDN map."""
        escaped_path = str(self.path).replace("\\", "\\\\").replace('"', '\\"')
        if self.sha256:
            return f'{{:id {self.id} :path "{escaped_path}" :sha256 "{self.sha256}"}}'
        return f'{{:id {self.id} :path "{escaped_path}"}}'


def read_pkg_manifest_meta(pkg_dir: Path | str) -> PackageLockEntry:
    """Parse `:id` and optional `:sha256` from `<pkg_dir>/pkg.edn`."""
    resolved = Path(pkg_dir).resolve()
    manifest_file = resolved / "pkg.edn"
    if not manifest_file.is_file():
        raise FileNotFoundError(f"Package manifest not found at {manifest_file}")
    text = manifest_file.read_text(encoding="utf-8")
    id_match = _ID_RE.search(text)
    if not id_match:
        raise ValueError(f"Missing :id in {manifest_file}")
    sha_match = _SHA_RE.search(text)
    return PackageLockEntry(
        id=id_match.group(1),
        path=resolved,
        sha256=sha_match.group(1) if sha_match else None,
    )


def discover_workspace_packages(search_roots: Iterable[Path | str]) -> list[PackageLockEntry]:
    """Discover all `kimun/packages/**/pkg.edn` under `search_roots`, sorted by `:id`."""
    by_id: dict[str, PackageLockEntry] = {}
    for root in search_roots:
        pkg_root = Path(root).resolve() / "kimun" / "packages"
        if not pkg_root.is_dir():
            continue
        for manifest_path in sorted(pkg_root.rglob("pkg.edn")):
            entry = read_pkg_manifest_meta(manifest_path.parent)
            by_id.setdefault(entry.id, entry)
    return [by_id[k] for k in sorted(by_id.keys())]


def write_kimun_lock(workspace_root: Path | str, entries: Sequence[PackageLockEntry]) -> Path:
    """Write deterministic `kimun.lock.edn` under `workspace_root` sorted by `:id`."""
    root = Path(workspace_root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    ordered = sorted(entries, key=lambda e: (e.id, str(e.path)))
    body = "[\n " + "\n ".join(e.to_edn() for e in ordered) + "\n]\n" if ordered else "[]\n"
    lock_path = root / "kimun.lock.edn"
    lock_path.write_text(body, encoding="utf-8")
    return lock_path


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
