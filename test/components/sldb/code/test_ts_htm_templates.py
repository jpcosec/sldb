"""A tagged template whose tag is `html` (htm) is read like JSX: its elements' handlers carry the
same `{element, attribute, handler, calls, attributes}` as the JSX equivalent, `${...}` counts as
the attribute expression, and `Route`/`Link` inside it give routes/links with the original line.
Any other tag gives nothing. Synthetic `.js` corpus only.
Skipped without the `[code]` extra."""

from __future__ import annotations

from pathlib import Path

import pytest

from sldb.code.runtime import available
from sldb.code.scan import scan_file

pytestmark = pytest.mark.skipif(not available(".js"), reason="tree-sitter-typescript not installed (extra [code])")


def _facts(tmp_path: Path, source: str) -> dict[str, dict]:
    (tmp_path / "view.js").write_text(source, encoding="utf-8")
    return {f["qualified_name"]: f for f in scan_file("view.js", tmp_path)}


def test_html_template_handler_matches_its_jsx_equivalent(tmp_path):
    src = "export function View(fn) { return html`<button data-testid=\"guardar\" onClick=${fn}>Guardar</button>`; }\n"
    fact = _facts(tmp_path, src)["View"]
    assert fact["kind"] == "component"
    assert fact["attrs"]["handlers"] == [{"element": "button", "attribute": "onClick", "handler": "fn",
                                          "calls": ["fn"], "attributes": {"data-testid": "guardar"}}]


def test_inline_and_call_handlers_and_omitted_attributes(tmp_path):
    src = ("export function View(label) { return html`<button aria-label=\"Guardar\" data-testid=${label} role"
           " onClick=${() => { save(x); log(); }}>Guardar</button>"
           "<input onChange=${save(y)} onBlur=${obj.save}/>`; }\n")
    handlers = _facts(tmp_path, src)["View"]["attrs"]["handlers"]
    assert [(h["attribute"], h["handler"], h["calls"], h["attributes"]) for h in handlers] == [
        ("onClick", "save", ["save", "log"], {"aria-label": "Guardar"}),
        ("onChange", "save", ["save"], {})]


def test_other_tags_give_no_facts(tmp_path):
    src = "export function View(fn) { return foo`<button onClick=${fn}>x</button>`; }\n"
    fact = _facts(tmp_path, src)["View"]
    assert "handlers" not in fact["attrs"]


def test_routes_and_links_of_an_html_template_keep_the_original_line(tmp_path):
    src = ("export function View() {\n"
           "  return html`<nav><Link to=\"/\">Home</Link>\n"
           "    <Route path=\"/p\" element=${<Home />} /></nav>`;\n}\n")
    fact = _facts(tmp_path, src)["View"]
    assert fact["attrs"]["links"] == [{"element": "Link", "to": "/", "line": 2}]
    assert fact["attrs"]["routes"] == [{"path": "/p", "component": "Home", "line": 3}]


def test_jsx_and_html_handlers_keep_source_order(tmp_path):
    src = ("export function View() { return [<button onClick={a} />, "
           "html`<button onClick=${b}>x</button>`]; }\n")
    handlers = _facts(tmp_path, src)["View"]["attrs"]["handlers"]
    assert [h["handler"] for h in handlers] == ["a", "b"]
