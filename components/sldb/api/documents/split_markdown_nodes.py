"""Split Markdown text into its high-level AST nodes, without touching any store."""

from __future__ import annotations

from sldb.core.ast import AST_Handler


def split_markdown_nodes(text: str) -> list:
    """The block nodes of `text`, as `AST_Handler().split_nodes` produces them."""
    return AST_Handler().split_nodes(text)
