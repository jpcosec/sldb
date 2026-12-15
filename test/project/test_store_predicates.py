"""Los predicados del store tras el retiro de `sldb predicates ...`.

La superficie `predicates_*` (API y CLI) salió en la fase 1 del retiro
(`docs/architecture/primitive-catalog-retiro.md`): ningún consumidor la usaba.
Lo que queda es el dato: `stores init` siembra predicados editables en el
índice y `docs recover` resuelve un `[predicado:: [[destino]]]` con el eje de
una definición registrada en el store.
"""

from __future__ import annotations

import json

from sldb.cli import main as cli_main
from sldb.store.io import load_store_index, save_store_index
from sldb.store.models import PredicateEntry


def test_store_init_seeds_editable_predicates(tmp_path, capsys):
    assert cli_main(["stores", "init", "--path", str(tmp_path)]) == 0
    capsys.readouterr()

    index = load_store_index(tmp_path / ".sldb")
    seeded = {item.name: item for item in index.predicates}
    assert {"implements", "grounded_by"} <= set(seeded)
    assert seeded["implements"].axis == "HOW"


def test_docs_recover_uses_a_custom_store_predicate(tmp_path, capsys):
    assert cli_main(["stores", "init", "--path", str(tmp_path)]) == 0
    store = tmp_path / ".sldb"
    index = load_store_index(store)
    index.predicates.append(
        PredicateEntry(name="depends_on", axis="DEPENDENCY", description="Declares a dependency.")
    )
    save_store_index(store, index)

    target = tmp_path / "target.md"
    target.write_text("# Target\n", encoding="utf-8")
    source = tmp_path / "source.md"
    source.write_text("[depends_on:: [[target.md]]]", encoding="utf-8")
    capsys.readouterr()

    assert cli_main(["docs", "recover", str(source), "--store", str(store), "--format", "json"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["links"][0]["predicate"] == "depends_on"
    assert result["links"][0]["w5h1_type"] == "DEPENDENCY"
