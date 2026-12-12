"""A JSX handler carries `attributes`: the plain string-literal values of the static attributes of
its element (`data-testid`, `aria-label`, `role`, `name`, `type`, `id`, `title`), whether written
`attr="x"` or `attr={'x'}`; anything else (a non-literal value, another attribute, a bare
attribute) is omitted, so an element without any of them gives `{}`.
Skipped without the `[code]` extra."""

from __future__ import annotations

from pathlib import Path

import pytest

from sldb.code.runtime import available
from sldb.code.scan import scan_file

pytestmark = pytest.mark.skipif(not available(".tsx"), reason="tree-sitter-typescript not installed (extra [code])")


def _handlers(tmp_path: Path, source: str) -> list[dict]:
    (tmp_path / "c.tsx").write_text(source, encoding="utf-8")
    (fact,) = [f for f in scan_file("c.tsx", tmp_path) if f["qualified_name"] == "C"]
    return fact["attrs"]["handlers"]


def test_literal_attributes_of_the_element_carried_by_the_handler(tmp_path):
    handlers = _handlers(tmp_path, 'export function C() { return <button data-testid="save" aria-label="Guardar" onClick={save} />; }\n')
    assert handlers == [{"element": "button", "attribute": "onClick", "handler": "save", "calls": ["save"],
                         "attributes": {"data-testid": "save", "aria-label": "Guardar"}}]


def test_every_listed_name_and_the_braced_literal_form_in_an_opening_element(tmp_path):
    src = ("export function C() { return <form role=\"search\" name={'f'} type=\"x\" id=\"i\" title={'T'} onSubmit={go}>"
           "<span data-testid=\"in\" /></form>; }\n")
    (handler,) = _handlers(tmp_path, src)
    assert handler["attributes"] == {"role": "search", "name": "f", "type": "x", "id": "i", "title": "T"}


def test_non_literal_bare_unlisted_and_absent_attributes_are_omitted(tmp_path):
    src = ("export function C(label) { return <button aria-label={label} data-other=\"o\" className=\"c\""
           " role onClick={save} />; }\n")
    (handler,) = _handlers(tmp_path, src)
    assert handler["attributes"] == {}
    (handler,) = _handlers(tmp_path, "export function C() { return <button onClick={save} />; }\n")
    assert handler["attributes"] == {}


def test_several_handlers_of_one_element_share_its_attributes(tmp_path):
    src = 'export function C() { return <input data-testid="in" onChange={a} onBlur={b} />; }\n'
    assert [h["attributes"] for h in _handlers(tmp_path, src)] == [{"data-testid": "in"}, {"data-testid": "in"}]
