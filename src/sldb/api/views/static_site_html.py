"""Shared HTML shell of the static reader pages of `export_static_site`."""

from __future__ import annotations

import json
from typing import Any

from sldb.api.views.static_site_markdown import esc

_SEARCH_BODY = (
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


def embedded_json(data: Any, view: str) -> str:
    """A view result embedded in the page, as the data a reader draws the view from."""
    body = json.dumps(data, sort_keys=True, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/json" data-view="{esc(view)}" id="view-result">{body}</script>'


def shell(title: str, body: str) -> str:
    return (
        "<!DOCTYPE html>\n"
        '<html lang="es">\n<head>\n<meta charset="utf-8">\n'
        f"<title>{esc(title)}</title>\n</head>\n<body>\n"
        '<nav><a href="index.html">Portada</a> · <a href="search.html">Buscar</a></nav>\n'
        f"{body}\n</body>\n</html>\n"
    )


def search_html() -> str:
    """The static search page: filters `search-index.json` in the browser, no server."""
    return shell("Buscar", _SEARCH_BODY)
