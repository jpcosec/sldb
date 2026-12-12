"""A JSX handler carries `calls`: the callees (as `ts_callee` names them) of every call in the
body of its inline function, in source order, so each handler names the calls that are its own;
for `{identifier}` and `{call(...)}` it is `[handler]`. `handler` stays the first call (or the
identifier) as before. Skipped without the `[code]` extra."""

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


def test_inline_handler_names_all_the_calls_of_its_body(tmp_path):
    src = ("export function C() { return <div>"
           "<button onClick={() => { a(); b(1); }} />"
           "<input onChange={() => c()} />"
           "</div>; }\n")
    handlers = _handlers(tmp_path, src)
    assert [(h["attribute"], h["handler"], h["calls"]) for h in handlers] == [
        ("onClick", "a", ["a", "b"]), ("onChange", "c", ["c"])]


def test_identifier_and_direct_call_handlers_carry_only_themselves(tmp_path):
    src = ("export function C() { return <div>"
           "<button onClick={save} />"
           "<input onChange={save(x)} onBlur={() => client.save()} />"
           "</div>; }\n")
    handlers = _handlers(tmp_path, src)
    assert [(h["attribute"], h["handler"], h["calls"]) for h in handlers] == [
        ("onClick", "save", ["save"]), ("onChange", "save", ["save"]),
        ("onBlur", "client.save", ["client.save"])]


def test_every_handler_of_a_component_carries_calls(tmp_path):
    src = ("export function C() { return <button onClick={() => { a(); b(1); c.d(); }} "
           "onChange={() => e()} />; }\n")
    (click, change) = _handlers(tmp_path, src)
    assert click["calls"] == ["a", "b", "c.d"] and click["handler"] == "a"
    assert change["calls"] == ["e"] and change["handler"] == "e"
