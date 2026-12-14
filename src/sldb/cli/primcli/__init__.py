"""La CLI nueva para personas: un cliente fino del servidor de primitivas.

En paralelo a la CLI vieja (`sldb.cli.main`), sin tocarla: cada comando es el
nombre de una primitiva del catálogo (`contracts/primitive_catalog.json`, tal
como la sirve `sldb.mcp.primitives`) y se resuelve en una sola llamada a esa
primitiva con un objeto JSON. Esta CLI no define operaciones propias: traduce
los argumentos a ese JSON, imprime el sobre común del servidor tal cual y
sale con la clase de salida del sobre. Lo que en el catálogo es setup, make,
hooks o `tools/` (§4) no aparece acá.

Uso: ``python -m sldb.cli.primcli --store <project>/.sldb <primitiva>`` con
el JSON como posicional, con ``--input <ruta|->`` o campo a campo con
``--arg clave=valor`` (el valor se lee como JSON si parsea; si no, como texto).
"""

from .catalog import COMMANDS
from .client import PrimitiveClient
from .main import main

__all__ = ["COMMANDS", "PrimitiveClient", "main"]
