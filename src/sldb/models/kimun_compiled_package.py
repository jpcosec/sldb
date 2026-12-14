"""El paquete Kimun compilado: el texto, su manifiesto y lo que no bajó a Ring 1."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CompiledPackage:
    """Deterministic Ring 1 Kimun package compiled from Pydantic `StructuredNLDoc` models."""

    pkg_id: str
    context: str
    entry: str
    clojure_text: str
    pkg_edn: str
    sha256: str
    lost: list[dict[str, str]]
    models: list[str]
