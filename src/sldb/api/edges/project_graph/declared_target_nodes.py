"""Files and directories that documents declare in a frontmatter field, made nodes so references resolve."""

from __future__ import annotations

from pathlib import Path, PurePosixPath

from sldb.api.edges.project_graph.declared_file_targets import DeclaredFileTargets
from sldb.api.edges.project_graph.file_node import FileNode
from sldb.api.edges.project_graph.frontmatter_mapping import frontmatter_mapping
from sldb.api.edges.project_graph.node_provenance import NodeProvenance
from sldb.store.source_guard import aggregate_text


class DeclaredTargetNodes:
    """File nodes for declared targets no path rule made a node and no surface holds."""

    def __init__(self, root: Path, extractor: str) -> None:
        """Keep the (resolved) project root and the extractor name."""
        self.root = root
        self.extractor = extractor

    def __call__(self, declarations: tuple[DeclaredFileTargets, ...], taken: set[str]) -> list[FileNode]:
        """One node per new declared file, in declaring-document order.

        Args:
            declarations: The declaring fields to read.
            taken: Paths that are already nodes or documents; grows with every node made.

        Returns:
            The new nodes.
        """
        nodes: list[FileNode] = []
        for declaration in declarations:
            for path in self._declaring_documents(declaration):
                for target in self._declared_paths(path, declaration.field):
                    if target not in taken:
                        taken.add(target)
                        nodes.append(self._node(target, declaration))
        return nodes

    def _declaring_documents(self, declaration: DeclaredFileTargets) -> list[Path]:
        directory = self.root / declaration.directory
        return sorted(path for path in directory.rglob(declaration.pattern) if path.is_file()) if directory.exists() else []

    def _declared_paths(self, document: Path, field: str) -> list[str]:
        """The declared repo-relative files or directories (a scalar or a list field), each an existing plain path in the project.

        An explicitly declared target becomes a node even under a `FileExclusions` tree: the walk's exclusions never veto a declaration.
        """
        paths: list[str] = []
        for value in _field_values(self.root, document, field):
            normalized = value.removeprefix("./").rstrip("/")
            if not normalized or normalized.startswith("/") or ".." in PurePosixPath(normalized).parts or ":" in normalized:
                continue
            if (self.root / normalized).resolve().is_relative_to(self.root) and (self.root / normalized).exists():
                paths.append(PurePosixPath(normalized).as_posix())
        return paths

    def _node(self, path: str, declaration: DeclaredFileTargets) -> FileNode:
        provenance = NodeProvenance(path=path, source_kind=declaration.source_kind, extractor=self.extractor)
        file_kind = "directory" if (self.root / path).is_dir() else declaration.file_kind
        return FileNode(id=f"{declaration.kind}:{path}", kind=declaration.kind, identity=path, path=path, file_kind=file_kind, provenance=provenance)


def _field_values(root: Path, document: Path, field: str) -> list[str]:
    """The field's string values: one for a scalar, each string item for a list, none otherwise."""
    try:
        text = aggregate_text(root, document, document.relative_to(root).as_posix())
    except (OSError, UnicodeDecodeError):
        return []
    if text is None:
        return []
    value = (frontmatter_mapping(text) or {}).get(field)
    items = value if isinstance(value, list) else [value]
    return [item.strip() for item in items if isinstance(item, str) and item.strip()]
