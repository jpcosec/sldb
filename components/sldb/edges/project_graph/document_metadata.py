"""A document's declared id and title, parsed once per text of its file."""

from __future__ import annotations

import os
from pathlib import Path

import yaml

from sldb.edges.project_graph.frontmatter_mapping import frontmatter_mapping
from sldb.store.source_guard import aggregate_text
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

# path -> (lstat signature, metadata)
_METADATA = register_process_cache("edges.project_graph.document_metadata._METADATA", BoundedCache(max_entries=8192), by_project_root=True)


def document_metadata(path: Path, root: Path | None = None) -> dict[str, str]:
    """`id` and `title` of a document: from YAML, frontmatter, or its `# ` heading and `ID:` line.

    Args:
        path: The document file.
        root: The project root: a path the read guard refuses there (outside it, or a symlink)
            is warned and carries no metadata. None: the file's own folder (a symlink is still refused).

    Returns:
        A fresh mapping holding the keys that were found.
    """
    root = root if root is not None else path.absolute().parent
    signature = _lstat_signature(path)
    hit = _METADATA.get(str(path))
    if hit is not None and signature is not None and hit[0] == signature:
        return dict(hit[1])
    if (text := aggregate_text(root, path, path.relative_to(root).as_posix() if path.is_relative_to(root) else path.name)) is None:
        _METADATA.pop(str(path), None)
        return {}
    hit = _METADATA[str(path)] = (signature, _parse_metadata(path, text))
    return dict(hit[1])


def _lstat_signature(path: Path) -> tuple[int, int, int, int] | None:
    """The file's state without reading it: an unchanged file keeps its parse (a board reads every
    document's id and title on each call). `lstat`, so a file replaced by a symlink is read again
    and refused by the guard."""
    try:
        st = os.lstat(path)
    except OSError:
        return None
    return (st.st_mtime_ns, st.st_size, st.st_ino, st.st_mode)


def _parse_metadata(path: Path, text: str) -> dict[str, str]:
    if path.suffix in {".yaml", ".yml"}:
        return _yaml_metadata(text)
    metadata = _text_metadata(text)
    frontmatter = _mapping_metadata(frontmatter_mapping(text) or {})
    if frontmatter:
        metadata.update(frontmatter)
    return metadata


def _yaml_metadata(text: str) -> dict[str, str]:
    try:
        loaded = yaml.safe_load(text)
    except yaml.YAMLError:
        return {}  # a file that is not a single YAML document carries no document metadata
    return _mapping_metadata(loaded) if isinstance(loaded, dict) else {}


def _mapping_metadata(loaded: dict) -> dict[str, str]:
    return {key: loaded[key].strip() for key in ("id", "title") if isinstance(loaded.get(key), str) and loaded[key].strip()}


def _text_metadata(text: str) -> dict[str, str]:
    metadata: dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("# ") and "title" not in metadata:
            metadata["title"] = stripped.removeprefix("# ").strip()
        if stripped.startswith("ID:") and "id" not in metadata:
            metadata["id"] = stripped.removeprefix("ID:").strip()
        if "id" in metadata and "title" in metadata:
            break
    return metadata
