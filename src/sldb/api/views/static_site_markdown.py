"""Deterministic Markdown subset as HTML for `export_static_site` pages."""

from __future__ import annotations

import html
import re
from typing import Any

_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
_ITEM = re.compile(r"^\s*[-*]\s+(.*)$")
_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_CODE = re.compile(r"`([^`]+)`")
_BOLD = re.compile(r"\*\*([^*]+)\*\*")
_SLUG = re.compile(r"[^A-Za-z0-9._-]+")


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def slug(model: str, name: str) -> str:
    """The page file name of a document (`<model>-<name>.html`, other characters as `-`)."""
    return f"{_SLUG.sub('-', f'{model.lower()}-{name}').strip('-') or 'doc'}.html"


def inline(text: str) -> str:
    """One Markdown fragment as HTML: links, code spans and bold over escaped text."""
    out: list[str] = []
    pos = 0
    for match in _LINK.finditer(text):
        out.append(_emphasis(text[pos:match.start()]))
        out.append(f'<a href="{esc(match.group(2))}">{esc(match.group(1))}</a>')
        pos = match.end()
    out.append(_emphasis(text[pos:]))
    return "".join(out)


def _emphasis(text: str) -> str:
    escaped = _CODE.sub(r"<code>\1</code>", esc(text))
    return _BOLD.sub(r"<strong>\1</strong>", escaped)


class _Markdown:

    def __init__(self) -> None:
        self.blocks: list[str] = []
        self.paragraph: list[str] = []
        self.items: list[str] = []
        self.code: list[str] | None = None

    def flush_paragraph(self) -> None:
        if self.paragraph:
            self.blocks.append(f"<p>{inline(' '.join(self.paragraph))}</p>")
            self.paragraph.clear()

    def flush_items(self) -> None:
        if self.items:
            self.blocks.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in self.items) + "</ul>")
            self.items.clear()

    def _close_code(self) -> None:
        self.blocks.append(f"<pre>{esc(chr(10).join(self.code or []))}</pre>")
        self.code = None

    def _in_code(self, line: str) -> bool:
        if self.code is None:
            return False
        if line.strip().startswith("```"):
            self._close_code()
        else:
            self.code.append(line)
        return True

    def _open_code(self) -> None:
        self.flush_paragraph(); self.flush_items(); self.code = []

    def _heading_or_item(self, line: str) -> bool:
        if match := _HEADING.match(line):
            level = len(match.group(1)); self.flush_paragraph(); self.flush_items(); self.blocks.append(f"<h{level}>{inline(match.group(2).strip())}</h{level}>"); return True
        if match := _ITEM.match(line):
            self.flush_paragraph(); self.items.append(match.group(1).strip()); return True
        return False

    def feed(self, line: str) -> None:
        if self.code is not None:
            self._in_code(line); return
        if line.strip().startswith("```"):
            self._open_code(); return
        if self._heading_or_item(line):
            return
        if not line.strip():
            self.flush_paragraph(); self.flush_items(); return
        self.flush_items(); self.paragraph.append(line.strip())

    def finish(self) -> str:
        if self.code is not None:
            self._close_code()
        self.flush_paragraph(); self.flush_items()
        return "\n".join(self.blocks)


def markdown_to_html(markdown: str) -> str:
    """The rendered Markdown of a document as static HTML (headings, paragraphs, lists, fences)."""
    renderer = _Markdown()
    for line in markdown.splitlines():
        renderer.feed(line)
    return renderer.finish()
