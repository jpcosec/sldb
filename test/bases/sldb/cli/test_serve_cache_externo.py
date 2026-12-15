"""`sldb serve` ve altas, cambios y bajas hechos por otro proceso, sin reiniciar.

El servidor queda arriba (hilo HTTP en este proceso); cada mutación externa la hace
un subproceso aparte vía ``sldb.api``, como haría otro programa con el servidor
levantado. La siguiente lectura de ``/graph`` debe reflejarla en los tres casos.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from test_serve import _build_store, _request_json, _serve, _stop

WORKTREE = Path(__file__).resolve().parents[4]


def _external(store: Path, code: str) -> None:
    """Ejecuta `code` en otro proceso, con el store ligado por nombre de entorno."""
    env = {
        **os.environ,
        "PYTHONPATH": str(WORKTREE),
        "SLDB_TASK_STORE": str(store),
        "SLDB_TASK_PYTHONPATH": str(WORKTREE / "test" / "components" / "sldb" / "store"),
    }
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=WORKTREE,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert result.returncode == 0, f"proceso externo falló:\n{result.stdout}\n{result.stderr}"


def _titles_by_id(base_url: str) -> dict[str, str]:
    status, graph = _request_json(f"{base_url}/graph")
    assert status == 200
    return {doc["id"]: doc["payload"]["title"] for doc in graph["documents"]}


def test_serve_ve_alta_cambio_y_baja_externas(tmp_path: Path) -> None:
    store = _build_store(tmp_path)
    server, thread, base_url = _serve(store)
    try:
        assert _titles_by_id(base_url) == {"book": "My Book"}

        # Alta externa: otro proceso crea y trackea un documento vía la API.
        _external(
            store,
            "import sldb.api as api, os\n"
            "api.create_document(os.environ['SLDB_TASK_STORE'], 'SimpleBook', 'external.md',"
            " {'title': 'External Book'}, pythonpath=os.environ['SLDB_TASK_PYTHONPATH'])\n",
        )
        assert _titles_by_id(base_url) == {"book": "My Book", "external": "External Book"}

        # Cambio externo: otro proceso reescribe el payload de un documento existente.
        _external(
            store,
            "import sldb.api as api, os\n"
            "api.save_document_payload(os.environ['SLDB_TASK_STORE'], 'SimpleBook', 'external',"
            " {'title': 'External Changed'}, pythonpath=os.environ['SLDB_TASK_PYTHONPATH'])\n",
        )
        assert _titles_by_id(base_url) == {"book": "My Book", "external": "External Changed"}

        # Baja externa: otro proceso borra el documento trackeado.
        _external(
            store,
            "import sldb.api as api, os\n"
            "api.delete_document(os.environ['SLDB_TASK_STORE'], 'external',"
            " pythonpath=os.environ['SLDB_TASK_PYTHONPATH'])\n",
        )
        assert _titles_by_id(base_url) == {"book": "My Book"}
        assert not (tmp_path / "external.md").exists()
    finally:
        _stop(server, thread)
