"""El reporte de gobernabilidad (`tools/governability.py`): cada detector sobre una entrada fija.

Cada archivo de `tests/fixtures/governability/` tiene un caso que dispara su detector y otro
que se le parece y no lo dispara.
"""

import ast
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "test" / "project" / "fixtures" / "governability"
_spec = importlib.util.spec_from_file_location("governability", ROOT / "tools" / "governability.py")
gov = importlib.util.module_from_spec(_spec)
sys.modules["governability"] = gov  # @dataclass busca su módulo en sys.modules
_spec.loader.exec_module(gov)


def _tree(name: str) -> ast.Module:
    return ast.parse((FIXTURES / name).read_text(encoding="utf-8"))


def test_d1_reports_the_set_shared_by_three_functions_and_not_the_pair():
    funcs = gov.functions_with_params(_tree("d1_params.py"), "d1_params.py")
    found = gov.repeated_param_sets(funcs)
    assert found == [{
        "params": ["index", "root", "store"],
        "functions": ["d1_params.py:12:drop", "d1_params.py:4:read", "d1_params.py:8:write"],
    }]


def test_d1_reports_a_set_that_is_no_pairwise_intersection():
    funcs = {"f": frozenset("abcxy"), "g": frozenset("abcxz"), "h": frozenset("abcyz")}
    assert [r["params"] for r in gov.repeated_param_sets(funcs)] == [["a", "b", "c"]]


def test_d2_finds_literal_isinstance_and_match_chains_but_not_short_or_mixed_ones():
    found = gov.dispatch_chains(_tree("d2_dispatch.py"), "d2.py")
    assert sorted((f["kind"], f["where"], f["branches"]) for f in found) == [
        ("if-literal", "d2.py:8", 3),
        ("isinstance", "d2.py:36", 3),
        ("match-literal", "d2.py:46", 3),
    ]


def test_d2_finds_handler_dicts_but_not_constant_or_short_dicts():
    found = gov.handler_dicts(_tree("d2_dispatch.py"), "d2.py")
    assert [(f["where"], f["branches"]) for f in found] == [("d2.py:60", 4)]


def test_d3_finds_resources_and_imports_inside_functions_only():
    found = gov.deep_resources(_tree("d3_resources.py"), "store/d3.py")
    assert [(f["kind"], f["function"]) for f in found] == [
        ("open_store", "deep"), ("Path.cwd", "deep"), ("os.environ", "deep"), ("import", "deep"),
    ]


def test_d3_skips_the_entry_of_a_face():
    tree = _tree("d3_resources.py")
    assert gov.deep_resources(tree, "cli/commands/d3.py") == []
    assert gov.deep_resources(tree, "mcp/docs/tools.py") == []
    assert gov.deep_resources(tree, "mcp/docs/helpers.py") != []


def test_the_report_is_the_same_for_the_same_input():
    first = gov.summarize(_group())
    assert first == gov.summarize(_group())
    assert first["functions"] > 0 and len(first["D1"]) == 1 and len(first["D3"]) == 4


def _group():
    g = gov.Group()
    for path in sorted(FIXTURES.glob("*.py")):
        gov.measure_file(path, path.name, g)
    return g
