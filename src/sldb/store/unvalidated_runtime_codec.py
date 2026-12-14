from __future__ import annotations
from typing import Any
from sldb.runtime.validation import extract_model_data_unvalidated


class UnvalidatedRuntimeCodec:
    """Codec que extrae sin validar: una carga con este codec lee también los documentos que su
    modelo rechaza, para que quien escribe pueda juzgar el resultado de la escritura y no el
    estado previo. Nunca es el codec default: la caché no guarda payloads sin validar."""
    def extract(self, model_type: Any, markdown_text: str) -> dict[str, Any]:
        return extract_model_data_unvalidated(model_type, markdown_text)
