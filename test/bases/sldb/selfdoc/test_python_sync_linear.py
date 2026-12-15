"""Un sync de símbolos de Python cuesta lo que sus documentos, no lo que cuesta cada uno por
los anteriores: los índices derivados (semántica, secciones, edges), el roster del modelo y
las reglas `on_write` se evalúan una vez por lote, no una vez por documento (eso era
cuadrático: con ~7.200 símbolos, `stores build` tardaba horas; cada chequeo de reglas
recargaba el grafo de reglas y re-escaneaba el índice, ~0,6 s por símbolo en el store real).
Se cuenta, no se cronometra: el conteo es estable."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from sldb.api import add_model, create_document, init_store, track_document_file
from sldb.cli import main
from sldb.stores.rules import rules_on_write as rules_module
from sldb.store import documents_hash
from sldb.store import ops as store_ops

REPO = Path(__file__).resolve().parents[4]
N = 40


def _project(tmp_path, symbols=N):
    (tmp_path / "src" / "demo").mkdir(parents=True)
    body = "".join(f'def f{i}():\n    """Símbolo {i}."""\n    return {i}\n\n\n' for i in range(symbols))
    (tmp_path / "src" / "demo" / "m.py").write_text(body, encoding="utf-8")
    sp = init_store(tmp_path).store_path
    add_model(sp, "sldb.models.relation_type_doc:RelationTypeDoc")
    (tmp_path / "types").mkdir()
    for name in ("contains", "imports", "references"):
        shutil.copy(REPO / "sldb" / "relation_types" / f"{name}.md", tmp_path / "types" / f"{name}.md")
        track_document_file(sp, "RelationTypeDoc", tmp_path / "types" / f"{name}.md", name)
    return sp


@pytest.fixture
def counts(monkeypatch):
    seen = {"semantic": 0, "sections": 0, "edges": 0, "compose": 0, "rules": 0}
    original_rules = rules_module.check_on_write_batch

    def counting_rules(*args, **kwargs):
        seen["rules"] += 1
        return original_rules(*args, **kwargs)

    monkeypatch.setattr(rules_module, "check_on_write_batch", counting_rules)
    original_compose = documents_hash._compose

    def counting_compose(*args, **kwargs):
        seen["compose"] += 1
        return original_compose(*args, **kwargs)

    monkeypatch.setattr(documents_hash, "_compose", counting_compose)
    for key, name in (("semantic", "rebuild_semantic_indexes"), ("sections", "rebuild_sections_indexes"),
                      ("edges", "rebuild_edges_indexes")):
        original = getattr(store_ops, name)

        def counting(*args, _key=key, _original=original, **kwargs):
            seen[_key] += 1
            return _original(*args, **kwargs)

        monkeypatch.setattr(store_ops, name, counting)
    return seen


def _sync(tmp_path, capsys):
    capsys.readouterr()
    assert main(["selfdoc", "python-sync", "--source-root", "src", "--system", "demo"]) == 0
    return json.loads(capsys.readouterr().out)


def test_un_sync_reconstruye_los_derivados_una_vez_no_por_documento(tmp_path, monkeypatch, capsys, counts):
    _project(tmp_path)
    monkeypatch.chdir(tmp_path)
    for key in counts:
        counts[key] = 0
    report = _sync(tmp_path, capsys)
    assert report["written"] == N
    assert len(list((tmp_path / "knowledge" / "symbols").glob("*.md"))) == N
    # Sin el arreglo: N reconstrucciones de cada derivado (una por `track`), no una por lote.
    assert counts["semantic"] == counts["sections"] == counts["edges"] == 1
    # Sin el arreglo: un chequeo de reglas por símbolo (uno por `track`), no uno por lote.
    assert counts["rules"] == 1
    # Y el roster del modelo se compone una vez al empezar, no tras cada `note` (con el resumen
    # diferido, el disco no se movía y cada nota recomponía todos los shards: otro término N²).
    assert counts["compose"] <= 2

    # Y un segundo sync con un símbolo cambiado (vía `save_document_payload`, diferido igual):
    # también una sola reconstrucción, y el documento queda consistente con el índice.
    path = tmp_path / "src" / "demo" / "m.py"
    path.write_text(path.read_text(encoding="utf-8").replace('"""Símbolo 3."""', '"""Símbolo 3 cambiado."""'),
                    encoding="utf-8")
    for key in counts:
        counts[key] = 0
    report = _sync(tmp_path, capsys)
    assert report["written"] == N  # todos comparten el source_sha256 del módulo: renacen todos
    changed = next((tmp_path / "knowledge" / "symbols").glob("*m-f3.md"))
    assert "Símbolo 3 cambiado." in changed.read_text(encoding="utf-8")
    assert counts["semantic"] == counts["sections"] == counts["edges"] == 1
    assert counts["rules"] == 1  # vía `save_document_payload`: también una sola vez por lote
    assert counts["compose"] <= 2
    assert _sync(tmp_path, capsys)["written"] == 0  # nada queda a medio reconstruir


def test_un_sync_sigue_fallando_si_una_regla_on_write_del_lote_se_rompe(tmp_path, monkeypatch, capsys):
    # Diferir no es saltear: las reglas del lote se evalúan una vez al final y un error
    # rompe el sync (antes rompía en el primer documento, sin escribir los demás).
    sp = _project(tmp_path, symbols=3)
    add_model(sp, "sldb.models.knowledge_surface:PythonSymbolDoc", str(tmp_path))
    add_model(sp, "sldb.models.rule_doc:RuleDoc", str(tmp_path))
    create_document(sp, "RuleDoc", tmp_path / "rules" / "never.md",
                    {"title": "never", "subject": "model <= PythonSymbolDoc",
                     "condition": 'purpose = "never-satisfied"', "severity": "error",
                     "moment": "on_write", "message": "", "where": ""},
                    "never", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    capsys.readouterr()
    with pytest.raises(SystemExit):
        main(["selfdoc", "python-sync", "--source-root", "src", "--system", "demo"])
