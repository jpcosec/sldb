"""JSX router facts: each `<Route>` of a component gives `{path, component, line}` (the literal
`path`, `None` when it is not a string literal or is absent as in an index route, and the element
name of `element={<Home />}`) and each `<Link>`/`<NavLink>` gives `{element, to, line}` (the literal
`to`, `None` when dynamic); they ride on the containing fact's `attrs` as `routes`/`links`, which
is absent when the component has none. Other elements (`a`, `nav`, `Routes`) give nothing.
Skipped without the `[code]` extra."""

from __future__ import annotations

from pathlib import Path

import pytest

from sldb.code.runtime import available
from sldb.code.scan import scan_file

pytestmark = pytest.mark.skipif(not available(".tsx"), reason="tree-sitter-typescript not installed (extra [code])")

SRC = """import { Routes, Route, Link, NavLink } from "react-router-dom";
export function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path={'/item/:id'} element={<Item />} />
      <Route index element={<Dashboard />} />
    </Routes>
  );
}
export function Nav({ id }) {
  return (
    <nav>
      <Link to="/">Home</Link>
      <NavLink to={'/item'}>Item</NavLink>
      <Link to={id}>dyn</Link>
      <a href="/plain">plain</a>
    </nav>
  );
}
"""


def _facts(tmp_path: Path, source: str) -> dict[str, dict]:
    (tmp_path / "app.tsx").write_text(source, encoding="utf-8")
    return {f["qualified_name"]: f for f in scan_file("app.tsx", tmp_path)}


def test_routes_and_links_of_a_synthetic_router(tmp_path):
    facts = _facts(tmp_path, SRC)
    assert facts["App"]["path"] == "app.tsx"
    assert facts["App"]["attrs"]["routes"] == [
        {"path": "/", "component": "Home", "line": 5},
        {"path": "/item/:id", "component": "Item", "line": 6},
        {"path": None, "component": "Dashboard", "line": 7},
    ]
    assert facts["Nav"]["attrs"]["links"] == [
        {"element": "Link", "to": "/", "line": 14},
        {"element": "NavLink", "to": "/item", "line": 15},
        {"element": "Link", "to": None, "line": 16},
    ]


def test_no_routes_or_links_key_without_them_and_identifier_element(tmp_path):
    facts = _facts(tmp_path, 'export function C() { return <button onClick={save} />; }\n'
                             'export function D() { return <Route path="/p" element={Plain} />; }\n')
    assert "routes" not in facts["C"]["attrs"] and "links" not in facts["C"]["attrs"]
    assert facts["D"]["attrs"]["routes"] == [{"path": "/p", "component": "Plain", "line": 2}]
