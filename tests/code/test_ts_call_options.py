"""A TS call carries `options`: the plain string-literal values of its second argument when that
argument is an object literal (`fetch(path, {method: 'POST'})` -> `{'method': 'POST'}`), else {}.
Skipped without the `[code]` extra."""

from __future__ import annotations

from pathlib import Path

import pytest

from sldb.code.runtime import available
from sldb.code.scan import scan_file

pytestmark = pytest.mark.skipif(not available(".ts"), reason="tree-sitter-typescript not installed (extra [code])")


def _calls(tmp_path: Path, source: str) -> list[dict]:
    (tmp_path / "m.ts").write_text(source, encoding="utf-8")
    (fact,) = [f for f in scan_file("m.ts", tmp_path) if f["qualified_name"] == "f"]
    return fact["attrs"]["calls"]


def test_method_from_the_second_argument_object_literal(tmp_path):
    calls = _calls(tmp_path, "export function f() { fetch('/api/x', {method: 'POST'}); }\n")
    assert calls == [{"name": "fetch", "line": 1, "first_arg": "/api/x", "options": {"method": "POST"}, "canonical": True}]


def test_no_second_argument_or_a_non_literal_one_gives_empty_options(tmp_path):
    calls = _calls(tmp_path, "export function f(u, opts) { request('/y'); fetch(u, opts); }\n")
    assert [c["options"] for c in calls] == [{}, {}]


def test_only_plain_string_literal_values_of_named_keys(tmp_path):
    src = "export function f() { g('/x', {method: 'POST', mode: `cors`, 'x-y': \"v\", headers: {A: 'b'}, body: payload, n: 1, ...rest, shorthand}); }\n"
    calls = _calls(tmp_path, src)
    assert calls[0]["options"] == {"method": "POST", "mode": "cors", "x-y": "v"}


def test_a_template_with_substitution_is_not_a_plain_literal(tmp_path):
    calls = _calls(tmp_path, "export function f(m) { g('/x', {method: `PO${m}ST`}); }\n")
    assert calls[0]["options"] == {}
