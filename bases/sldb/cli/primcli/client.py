"""El cliente: una llamada por comando a la primitiva homónima del servidor.

Sin FastMCP de por medio a propósito: `PrimitiveOps` es el objeto que
`build_server` expone como herramientas; llamarlo acá es la misma llamada que
haría un cliente MCP, sin pedir el extra `mcp` para leer un store. El nivel
lo fija quien invoca (`--level`), nunca el pedido, como en el servidor.
"""

from __future__ import annotations

from typing import Any

from .catalog import COMMANDS


class PrimitiveClient:
    """Cliente de un store: `call(nombre, pedido)` delega en la primitiva del servidor."""

    def __init__(self, store: str, level: int = 0, actor: str | None = None, ops: Any = None) -> None:
        self.ops = ops if ops is not None else self._server_ops(store, level, actor)

    @staticmethod
    def _server_ops(store: str, level: int, actor: str | None) -> Any:
        from sldb.mcp.primitives import PrimitiveOps

        return PrimitiveOps(store, level=level, actor=actor)

    def call(self, name: str, request: dict[str, Any]) -> dict[str, Any]:
        """Una primitiva, una llamada: el sobre del servidor vuelve tal cual."""
        if name not in COMMANDS:
            raise ValueError(f"no such primitive: {name!r}")
        return getattr(self.ops, name)(request)
