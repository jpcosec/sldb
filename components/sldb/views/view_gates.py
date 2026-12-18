"""`transitions.gates`: a section's `holding`, `blocked` and `waiting` edges merged into one list
of gates, one per relation, in the order `transitions.relation` declares; a relation's gate is
its first edge in `holding`, else in `blocked`, else in `waiting`. A relation with no edge out
of the row's node has no gate. Each gate is `{relation_type, target, condition, holds, summary,
findings}`: `target` is what follows the last `:` or `/` of the edge's target, `holds` is True
when it came from `holding`, `summary` the first non-empty `what` among its findings, up to ` | `. The row also gets
`<key>_holding` and `<key>_total`."""

from __future__ import annotations

from typing import Any

BUCKETS = ("holding", "blocked", "waiting")


def row_gates(result: dict[str, list], relations: list[str], key: str) -> dict[str, Any]:
    """`{key: gates, key_holding, key_total}` from the `{holding, blocked, waiting}` of one row."""
    chosen: dict[str, tuple[str, dict[str, Any]]] = {}
    for bucket in BUCKETS:
        for edge in result.get(bucket, []):
            chosen.setdefault(edge["relation"], (bucket, edge))
    gates = [_gate(relation, *chosen[relation]) for relation in relations if relation in chosen]
    return {key: gates, f"{key}_holding": sum(gate["holds"] for gate in gates), f"{key}_total": len(gates)}


def _gate(relation: str, bucket: str, edge: dict[str, Any]) -> dict[str, Any]:
    findings = list(edge.get("findings") or [])
    said = [str(f.get("what") or "") for f in findings if str(f.get("what") or "").strip()]
    summary = said[0].split(" | ")[0] if said else ""
    target = str(edge["target"]).replace("/", ":").rsplit(":", 1)[-1]
    return {"relation_type": relation, "target": target, "condition": (edge.get("metadata") or {}).get("condition") or "",
            "holds": bucket == "holding", "summary": summary, "findings": findings}
