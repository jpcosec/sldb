"""`transitions` of a ViewDoc section (GD25): `{from_field, relation}` plus optional `from_model` and `gates`, normalized."""

from __future__ import annotations

from typing import Any

TRANSITION_KEYS = ("from_field", "relation")
OPTIONAL_TRANSITION_KEYS = ("from_model", "gates")


def normalize_transitions(value: Any) -> dict[str, Any] | None:
    """`{from_field, relation}` (and optionally `from_model` and `gates`), or None when absent. `relation` is
    one relation type or a list of them; `from_model` qualifies a bare `from_field` value
    (`open` reads as `<from_model>:open`)."""
    if value is None:
        return None
    _check_transitions_shape(value)
    cleaned = _cleaned_transitions(value)
    _require_transition_names(cleaned)
    return _with_gates(_with_from_model(cleaned, value), value)


def _check_transitions_shape(value: Any) -> None:
    """Que `value` sea el mapping exacto de una transición: `TRANSITION_KEYS` y, a lo sumo, `from_model`."""
    if not isinstance(value, dict) or not set(TRANSITION_KEYS) <= set(value) or set(value) - {*TRANSITION_KEYS, *OPTIONAL_TRANSITION_KEYS}:
        raise ValueError(f"transitions must be a mapping with exactly {list(TRANSITION_KEYS)} and optionally from_model and gates, got {value!r}")


def _cleaned_transitions(value: dict) -> dict[str, Any]:
    """`from_field` y `relation` limpios: strings sin espacios, y `relation` lista salvo que ya viniera como tal."""
    relations = value["relation"] if isinstance(value["relation"], list) else [value["relation"]]
    cleaned: dict[str, Any] = {"from_field": str(value["from_field"] or "").strip(), "relation": [str(r or "").strip() for r in relations]}
    if not isinstance(value["relation"], list):
        cleaned["relation"] = cleaned["relation"][0]
    return cleaned


def _require_transition_names(cleaned: dict[str, Any]) -> None:
    """Que `from_field` y cada `relation` limpia queden no vacíos."""
    if not cleaned["from_field"] or not cleaned["relation"] or not all(cleaned["relation"]):
        raise ValueError("transitions.from_field and transitions.relation cannot be blank")


def _with_from_model(cleaned: dict[str, Any], value: dict) -> dict[str, Any]:
    """El `from_model` limpio sobre la transición, si venía; en blanco es un error."""
    if "from_model" not in value:
        return cleaned
    if not str(value["from_model"] or "").strip():
        raise ValueError("transitions.from_model cannot be blank")
    return {**cleaned, "from_model": str(value["from_model"]).strip()}


def _with_gates(cleaned: dict[str, Any], value: dict) -> dict[str, Any]:
    """El `gates` sobre la transición, si venía: el nombre de una clave de fila (un identificador)."""
    if "gates" not in value:
        return cleaned
    key = str(value["gates"] or "").strip()
    if not key.isidentifier():
        raise ValueError(f"transitions.gates must name a row key (an identifier), got {value['gates']!r}")
    return {**cleaned, "gates": key}
