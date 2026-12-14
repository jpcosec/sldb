"""The static reader pages of `export_static_site`: deterministic HTML, no assets, no clock.

A page is a document sheet (its payload fields), the body of its rendered Markdown (a small
deterministic subset: headings, paragraphs, lists, fences, emphasis, code and links), the
result its page view resolved embedded as JSON, and the exported documents it links to and
that link to it. Nothing here names a store path or a consumer: the same store and views
always produce the same bytes.
"""

from __future__ import annotations

import html
import json
import re
from typing import Any, Callable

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
    escaped = esc(text)
    escaped = _CODE.sub(r"<code>\1</code>", escaped)
    return _BOLD.sub(r"<strong>\1</strong>", escaped)


def markdown_to_html(markdown: str) -> str:
    """The rendered Markdown of a document as static HTML (headings, paragraphs, lists, fences)."""
    blocks: list[str] = []
    paragraph: list[str] = []
    items: list[str] = []
    code: list[str] | None = None

    def flush_paragraph() -> None:
        if paragraph:
            blocks.append(f"<p>{inline(' '.join(paragraph))}</p>")
            paragraph.clear()

    def flush_items() -> None:
        if items:
            blocks.append("<ul>" + "".join(f"<li>{inline(item)}</li>" for item in items) + "</ul>")
            items.clear()

    for line in markdown.splitlines():
        if code is not None:
            if line.strip().startswith("```"):
                blocks.append(f"<pre>{esc(chr(10).join(code))}</pre>")
                code = None
            else:
                code.append(line)
            continue
        heading = _HEADING.match(line)
        item = _ITEM.match(line)
        if line.strip().startswith("```"):
            flush_paragraph(); flush_items(); code = []
        elif heading:
            flush_paragraph(); flush_items()
            level = len(heading.group(1))
            blocks.append(f"<h{level}>{inline(heading.group(2).strip())}</h{level}>")
        elif item:
            flush_paragraph()
            items.append(item.group(1).strip())
        elif not line.strip():
            flush_paragraph(); flush_items()
        else:
            flush_items()
            paragraph.append(line.strip())
    if code is not None:
        blocks.append(f"<pre>{esc(chr(10).join(code))}</pre>")
    flush_paragraph(); flush_items()
    return "\n".join(blocks)


def embedded_json(data: Any, view: str) -> str:
    """A view result embedded in the page, as the data a reader draws the view from."""
    body = json.dumps(data, sort_keys=True, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/json" data-view="{esc(view)}" id="view-result">{body}</script>'


def _value(value: Any) -> str:
    if isinstance(value, dict):
        return f"<pre>{esc(json.dumps(value, sort_keys=True, ensure_ascii=False))}</pre>"
    if isinstance(value, list):
        return esc(", ".join(_value(item) if not isinstance(item, dict) else json.dumps(item, sort_keys=True, ensure_ascii=False) for item in value))
    return esc(value)


def _links(title: str, links: list[tuple[str, str]], extra: Callable[[str], str] | None = None) -> str:
    if not links:
        return ""
    items = "".join(
        f'<li><a href="{esc(url)}">{esc(label)}</a>{extra(label) if extra else ""}</li>' for label, url in links
    )
    return f"<h2>{esc(title)}</h2>\n<ul>{items}</ul>"


def _shell(title: str, body: str) -> str:
    return (
        "<!DOCTYPE html>\n"
        '<html lang="es">\n<head>\n<meta charset="utf-8">\n'
        f"<title>{esc(title)}</title>\n</head>\n<body>\n"
        '<nav><a href="index.html">Portada</a> · <a href="search.html">Buscar</a></nav>\n'
        f"{body}\n</body>\n</html>\n"
    )


def cover_html(
    title: str,
    sections: list[tuple[str, list[tuple[str | None, list[dict[str, Any]]]]]],
    url_of: Callable[[str], str],
    title_of: Callable[[str], str],
    view_result: dict[str, Any],
) -> str:
    """The cover page: each section of the cover view (and group) as links to the pages."""
    parts = [f"<h1>{esc(title)}</h1>"]
    for key, groups in sections:
        parts.append(f"<h2>{esc(key)}</h2>")
        for value, rows in groups:
            if value is not None:
                parts.append(f"<h3>{esc(value)}</h3>")
            items = "".join(
                f'<li><a href="{esc(url_of(row["export_id"]))}">{esc(title_of(row["export_id"]))}</a></li>'
                for row in rows
            )
            parts.append(f"<ul>{items}</ul>")
    parts.append(embedded_json(view_result, view_result.get("view", "")))
    return _shell(title, "\n".join(parts))


def document_html(
    *,
    title: str,
    export_id: str,
    model: str,
    payload: dict[str, Any],
    body_html: str,
    view_name: str,
    view_result: dict[str, Any] | None,
    outgoing: list[tuple[str, str]],
    incoming: list[tuple[str, str]],
    incoming_field: Callable[[str], str],
) -> str:
    """One document page: sheet (payload fields), rendered body, embedded view, both link lists."""
    rows = "".join(
        f"<tr><th>{esc(key)}</th><td>{_value(payload[key])}</td></tr>" for key in sorted(payload)
    )
    parts = [
        f"<h1>{esc(title)}</h1>",
        f'<p>{esc(model)} · <code>{esc(export_id)}</code></p>',
        f"<table>{rows}</table>",
    ]
    if body_html:
        parts.append(body_html)
    parts.append(_links("Enlaces", outgoing))
    parts.append(_links("Enlazado desde", incoming, incoming_field))
    if view_result is not None:
        parts.append(embedded_json(view_result, view_name))
    return _shell(title, "\n".join(part for part in parts if part))


def search_html() -> str:
    """The static search page: filters `search-index.json` in the browser, no server."""
    body = (
        "<h1>Buscar</h1>\n"
        '<p><input id="q" type="search" aria-label="Buscar"></p>\n'
        '<ul id="results"></ul>\n'
        "<script>\n"
        "fetch('search-index.json').then(r => r.json()).then(entries => {\n"
        "  const show = () => {\n"
        "    const q = document.getElementById('q').value.toLowerCase();\n"
        "    document.getElementById('results').innerHTML = entries\n"
        "      .filter(e => !q || e.text.toLowerCase().includes(q))\n"
        "      .map(e => '<li><a href=\"' + e.url + '\">' + e.title + '</a> (' + e.export_id + ')</li>')\n"
        "      .join('');\n"
        "  };\n"
        "  document.getElementById('q').addEventListener('input', show); show();\n"
        "});\n"
        "</script>"
    )
    return _shell("Buscar", body)
