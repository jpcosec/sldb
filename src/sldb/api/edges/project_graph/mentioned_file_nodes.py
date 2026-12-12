"""Existing project files that opted-in line mentions name, made nodes so those mentions resolve."""

from __future__ import annotations

from pathlib import Path, PurePosixPath

from sldb.api.edges.project_graph.file_node import FileNode
from sldb.api.edges.project_graph.node_provenance import NodeProvenance
from sldb.api.edges.project_graph.path_text import has_path_prefix
from sldb.api.edges.project_graph.project_file_walk import ProjectFileWalk
from sldb.api.edges.project_graph.project_graph_config import ProjectGraphConfig
from sldb.api.edges.project_graph.text_declarations import line_declarations
from sldb.store.source_guard import aggregate_text


class MentionedFileNodes:
    """File nodes for mentions of `LineMentions(resolve_existing_files=True)` naming an existing file.

    The node's kind comes from the mention target's own `kind:` prefix when it carries one,
    else from the first matching file rule, else from the missing-target kinds, else `file`.
    Exclusions never veto an opted-in mention of a file that exists in the project.
    """

    def __init__(self, root: Path, config: ProjectGraphConfig) -> None:
        """Keep the (resolved) project root and the configuration the rules and kinds are read from."""
        self.root = root
        self.config = config
        self.rules = [rule for rule in config.line_mentions if rule.resolve_existing_files]
        self.walk = ProjectFileWalk(config.exclusions, config.file_rules)

    def __call__(self, documents: list[tuple[str, str]], taken: set[str]) -> list[FileNode]:
        """One node per new mentioned file, in (kind, path) document order.

        Args:
            documents: `(kind, repo-relative path)` pairs of the surface documents to read.
            taken: Paths that are already nodes or documents; grows with every node made.

        Returns:
            The new nodes.
        """
        nodes: list[FileNode] = []
        for kind, relative_path in documents:
            for rule in self.rules:
                if kind in rule.kinds and not any(has_path_prefix(relative_path, prefix) for prefix in rule.excluded_path_prefixes):
                    for declaration in line_declarations(self._lines(relative_path), rule):
                        node = self._node(declaration.target, taken)
                        if node is not None:
                            nodes.append(node)
        return nodes

    def _lines(self, relative_path: str) -> list[str]:
        """The document's lines, or none when it is no readable Markdown file."""
        path = self.root / relative_path
        if path.suffix != ".md":
            return []
        try:
            text = aggregate_text(self.root, path, relative_path)
        except (OSError, UnicodeDecodeError):
            return []
        return text.splitlines() if text is not None else []

    def _node(self, target: str, taken: set[str]) -> FileNode | None:
        """The file node a mention names, when it is a plain path to an existing file or directory in the project."""
        parsed = _parse_target(target)
        if parsed is None:
            return None
        prefix, normalized = parsed
        if normalized in taken or not (self.root / normalized).resolve().is_relative_to(self.root) or not (self.root / normalized).exists():
            return None
        taken.add(normalized)
        kind, file_kind = self._kind_of(prefix, normalized)
        return self._make(normalized, kind, file_kind)

    def _make(self, normalized: str, kind: str, file_kind: str) -> FileNode:
        """The file node for a mentioned path; a directory keeps `directory` as its file kind."""
        if (self.root / normalized).is_dir():
            file_kind = "directory"
        provenance = NodeProvenance(path=normalized, source_kind="line_mention_existing_file", extractor=self.config.file_extractor)
        return FileNode(id=f"{kind}:{normalized}", kind=kind, identity=normalized, path=normalized, file_kind=file_kind, provenance=provenance)

    def _kind_of(self, prefix: str, normalized: str) -> tuple[str, str]:
        """The `(kind, file_kind)` of a mentioned path: target prefix, then file rule, then missing-target kind, else `file`."""
        rule = self.walk.rule_for(normalized, PurePosixPath(normalized).name)
        if prefix:
            return prefix, rule.file_kind if rule is not None and rule.kind == prefix else "file"
        if rule is not None:
            return rule.kind, rule.file_kind
        parts = PurePosixPath(normalized).parts
        kind = next((item.kind for item in self.config.missing_target_kinds if item.matches(parts, normalized)), None)
        return (kind, "file") if kind else ("file", "file")


def _parse_target(target: str) -> tuple[str, str] | None:
    """`(kind prefix or \"\", normalized path)` of a mention target, or None when it is no plain project path."""
    candidate = target.strip()
    if not candidate or any(character.isspace() for character in candidate):
        return None
    prefix, path = "", candidate
    head, separator, rest = candidate.partition(":")
    if separator and head and "/" not in head and rest:
        prefix, path = head, rest
    normalized = path.removeprefix("./").rstrip("/")
    plain = normalized and not normalized.startswith("/") and ":" not in normalized and ".." not in PurePosixPath(normalized).parts
    return (prefix, PurePosixPath(normalized).as_posix()) if plain else None
