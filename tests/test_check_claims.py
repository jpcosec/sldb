"""La puerta de afirmaciones: el registro de cambios cuenta historia y no se le exigen rutas de hoy."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("check_claims", ROOT / "tools" / "check_claims.py")
check_claims = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_claims)

OLD = "- Movió `docs/viejo/borrado.md` y `src/sldb/ya_no.py`.\n"


def _run(tmp_path, monkeypatch, capsys, name: str, text: str):
    (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / name).write_text(text, encoding="utf-8")
    monkeypatch.setattr(check_claims, "ROOT", tmp_path)
    monkeypatch.setattr(check_claims, "subcommands", lambda: set())
    monkeypatch.setattr("sys.argv", ["check_claims", name])
    code = check_claims.main()
    return code, capsys.readouterr().out


def test_changelog_may_name_paths_that_no_longer_exist(tmp_path, monkeypatch, capsys):
    code, out = _run(tmp_path, monkeypatch, capsys, "CHANGELOG.md", OLD)
    assert code == 0, out


def test_any_other_document_still_fails_on_a_missing_path(tmp_path, monkeypatch, capsys):
    code, out = _run(tmp_path, monkeypatch, capsys, "README.md", OLD)
    assert code == 1 and "docs/viejo/borrado.md" in out


def test_error_codes_under_docs_are_not_paths(tmp_path, monkeypatch, capsys):
    code, out = _run(tmp_path, monkeypatch, capsys, "README.md", "Errores: `docs/missing` y `docs/ambiguous`.\n")
    assert code == 0, out


def test_evidence_folders_may_cite_paths_of_other_repos(tmp_path, monkeypatch, capsys):
    code, out = _run(tmp_path, monkeypatch, capsys, "docs/spec/principios/fichas/kimun.md", OLD)
    assert code == 0, out
