"""The store imports the rest of sldb through three seams only.

`sldb.store` is a typed-document engine sldb's models feed. Its other modules import nothing
from `sldb.core`, `sldb.models` or `sldb.runtime`, and nothing at all from `sldb.api`,
`sldb.cli` or `sldb.selfdoc`: errors come from `store/exceptions.py`, extraction from the
codec (`store/runtime_codec.py`), and what a model class says from `store/model_contract.py`.
A store packaged on its own replaces those three (task: desacoplar el store dentro de sldb).
The rules-language parser that used to live in the store now lives in `sldb.core.rules_language`;
the eight `store/graph/language/predicate_*.py` reexport shims and `store/query_engine/where_literal.py`
(which reexports `unquote` from the core tokenizer) are seams of the same kind.
"""

from __future__ import annotations

import ast
from pathlib import Path

STORE = Path(__file__).resolve().parents[2] / "components" / "sldb" / "store"
SEAMS = {"exceptions.py", "runtime_codec.py", "unvalidated_runtime_codec.py", "model_contract.py", "query_engine/where_literal.py"} | {
    f"graph/language/{name}.py"
    for name in (
        "predicate_ast", "predicate_atoms", "predicate_cursor", "predicate_parser",
        "predicate_paths", "predicate_reach", "predicate_terms", "predicate_tokens",
    )
}
LOWER = ("sldb.core", "sldb.models", "sldb.runtime")
UPPER = ("sldb.api", "sldb.cli", "sldb.selfdoc")


def _imports(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return [n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module] + [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]


def _offenders(prefixes: tuple[str, ...], skip_seams: bool) -> list[str]:
    found = []
    for path in sorted(STORE.rglob("*.py")):
        if skip_seams and path.relative_to(STORE).as_posix() in SEAMS:
            continue
        found += [f"{path.relative_to(STORE)}: {m}" for m in _imports(path) if m.startswith(prefixes)]
    return found


def test_only_the_seams_import_the_core_the_models_or_the_runtime():
    assert _offenders(LOWER, skip_seams=True) == []


def test_nothing_in_the_store_imports_the_layers_above_it():
    assert _offenders(UPPER, skip_seams=False) == []


def test_rule_doc_imports_the_rules_parser_from_core_not_from_the_store():
    rule_doc = Path(__file__).resolve().parents[2] / "components" / "sldb" / "models" / "rule_doc.py"
    imports = _imports(rule_doc)
    assert "sldb.core.rules_language.predicate_parser" in imports
    assert not [m for m in imports if m.startswith("sldb.store")]


def test_the_store_graph_language_shims_reexport_the_core_parser():
    from sldb.core.rules_language.predicate_ast import Predicate as CorePredicate
    from sldb.core.rules_language.predicate_parser import parse_predicate as core_parse
    from sldb.store.graph.language.predicate_ast import Predicate as ShimPredicate
    from sldb.store.graph.language.predicate_parser import parse_predicate as shim_parse

    assert shim_parse is core_parse
    assert ShimPredicate is CorePredicate
    assert shim_parse('has(title)').root == CorePredicate('has(title)', ("leaf", "has(title)", "has", ("title",))).root
