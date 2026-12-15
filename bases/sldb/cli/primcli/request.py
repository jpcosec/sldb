"""El pedido JSON de un comando: posicional, archivo o stdin, más `--arg` por campo."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


def parse_value(text: str) -> Any:
    """Un valor `--arg`: JSON si parsea (`2`, `["a"]`, `true`), el texto si no."""
    try:
        return json.loads(text)
    except (TypeError, ValueError):
        return text


def parse_assignment(text: str) -> tuple[str, Any]:
    """`clave=valor` en un par: la clave tal cual, el valor por `parse_value`."""
    key, sep, value = text.partition("=")
    if not sep or not key:
        raise ValueError(f"expected --arg key=value, got {text!r}")
    return key, parse_value(value)


def _json_object(text: str, source: str) -> dict[str, Any]:
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError(f"{source} must be a JSON object")
    return data


def _from_input(path: str) -> dict[str, Any]:
    text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    return _json_object(text, "the input")


def build_request(positional: str | None, assignments: list[str], input_path: str | None) -> dict[str, Any]:
    """El objeto JSON único de la primitiva: base (posicional o `--input`) y `--arg` encima."""
    request: dict[str, Any] = {}
    if positional:
        request.update(_json_object(positional, "the request argument"))
    if input_path:
        request.update(_from_input(input_path))
    for text in assignments:
        key, value = parse_assignment(text)
        request[key] = value
    return request
