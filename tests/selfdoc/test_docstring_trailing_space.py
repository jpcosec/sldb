"""A docstring that ends in spaces still materializes: the roundtrip of its symbol document holds (Governance CI, 2026-12-14)."""

from __future__ import annotations

from pathlib import Path

from sldb.selfdoc.python_materialize import plan_python_documents
from sldb.selfdoc.python_scanner import PythonScanner


def test_a_docstring_ending_in_spaces_roundtrips(tmp_path: Path) -> None:
    src = tmp_path / "src"
    (src / "pkg").mkdir(parents=True)
    (src / "pkg" / "__init__.py").write_text("", encoding="utf-8")
    (src / "pkg" / "mod.py").write_text('def f() -> None:\n    """Hace algo. """\n', encoding="utf-8")
    records = [r for r in PythonScanner()._file_symbols(src / "pkg" / "mod.py", src, None) if r.qualname == "f"]
    assert records

    plans = plan_python_documents(records, "demo", tmp_path / "knowledge")

    assert plans[0].payload.docstring == "Hace algo."
