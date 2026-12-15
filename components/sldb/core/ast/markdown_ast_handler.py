from collections import OrderedDict
from typing import List
from markdown_it import MarkdownIt
from markdown_it.token import Token
from markdown_it.tree import SyntaxTreeNode
from sldb.core.node import SLDBNode
from .base_ast_handler import BaseASTHandler
from sldb.ports.process_caches import register_process_cache

#: The token streams of the texts parsed last, by text: one write parses the same document
#: and the same templates several times (extract, render round trip, front matter, headings).
#: A stream is only read (`SyntaxTreeNode` walks it), so the same one serves every parse.
_PARSED = register_process_cache("core.ast.markdown_ast_handler._PARSED", OrderedDict(), clear_all_for_store=True)
_PARSED_MAX = 128
_PARSER: list[MarkdownIt] = []


def _parser() -> MarkdownIt:
    if not _PARSER:
        from mdit_py_plugins.front_matter import front_matter_plugin
        _PARSER.append(MarkdownIt("gfm-like").enable("table").use(front_matter_plugin))
    return _PARSER[0]


def parsed_tokens(raw_markdown: str) -> list[Token]:
    """The token stream of `raw_markdown`, parsed once while it is among the last ones parsed."""
    tokens = _PARSED.get(raw_markdown)
    if tokens is None:
        tokens = _PARSED[raw_markdown] = _parser().parse(raw_markdown)
        if len(_PARSED) > _PARSED_MAX:
            _PARSED.popitem(last=False)
    else:
        _PARSED.move_to_end(raw_markdown)
    return tokens


class MarkdownASTHandler(BaseASTHandler):
    """Handles parsing markdown strictly into high-level SLDBNode block nodes."""
    def __init__(self):
        self.md = _parser()

    def split_nodes(self, raw_markdown: str) -> List[SLDBNode]:
        root = SyntaxTreeNode(parsed_tokens(raw_markdown))
        return [self._convert(child) for child in root.children]

    def _convert(self, node: SyntaxTreeNode) -> SLDBNode:
        return SLDBNode(
            type=node.type,
            tag=node.tag,
            content=node.content,
            map=list(node.map) if node.map else None,
            children=[self._convert(c) for c in node.children],
            metadata=_token_metadata(node),
            _raw=node,
        )


def _token_metadata(node: SyntaxTreeNode) -> dict:
    """What the token carries beyond its text: a fence's language (`info`), the markup that
    opened it (`markup`: ``` or ~~~, `-` or `*`) and its attributes; only what is present."""
    token = node.token or node.nester_tokens.opening if not node.is_root else None
    found = {"info": getattr(token, "info", ""), "markup": getattr(token, "markup", ""), "attrs": dict(getattr(token, "attrs", None) or {})}
    return {key: value for key, value in found.items() if value}

