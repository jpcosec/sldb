"""El `kimun.lock.edn`: entradas fijadas de paquetes, su manifiesto y qué paquetes hay en el workspace."""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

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


def parse_manifest_entry(text: str, resolved: Path, manifest_file: Path) -> PackageLockEntry:
    """La entrada fijada que declara el texto de un `pkg.edn`: su `:id` y su `:sha256` si lo trae."""
    id_match = _ID_RE.search(text)
    if not id_match:
        raise ValueError(f"Missing :id in {manifest_file}")
    sha_match = _SHA_RE.search(text)
    return PackageLockEntry(id=id_match.group(1), path=resolved, sha256=sha_match.group(1) if sha_match else None)


def read_pkg_manifest_meta(pkg_dir: Path | str) -> PackageLockEntry:
    """Parse `:id` and optional `:sha256` from `<pkg_dir>/pkg.edn`."""
    resolved = Path(pkg_dir).resolve()
    manifest_file = resolved / "pkg.edn"
    if not manifest_file.is_file():
        raise FileNotFoundError(f"Package manifest not found at {manifest_file}")
    return parse_manifest_entry(manifest_file.read_text(encoding="utf-8"), resolved, manifest_file)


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
