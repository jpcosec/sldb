"""Los nombres de la CLI nueva: los del servidor de primitivas, sin lista propia."""

from sldb.mcp.primitives.ops import PRIMITIVE_NAMES

COMMANDS = PRIMITIVE_NAMES


def is_command(name: str) -> bool:
    """Si `name` es una primitiva del catálogo que el servidor sirve."""
    return name in COMMANDS
