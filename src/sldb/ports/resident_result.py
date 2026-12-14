"""El resultado normalizado de reenviar un comando al residente de Kimun."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ResidentResult:
    """Normalized result of forwarding a CLI command to a `kimun` resident."""

    exit_code: int
    output: str
    err: str | None
    envelope: dict[str, Any] | None
    elapsed_ms: float

    @property
    def ok(self) -> bool:
        return self.exit_code == 0 and (self.envelope is None or bool(self.envelope.get("ok", True)))

    @property
    def data(self) -> Any:
        if isinstance(self.envelope, dict):
            return self.envelope.get("data")
        return None
