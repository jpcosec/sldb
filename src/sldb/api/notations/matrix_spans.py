"""Los tramos contiguos que un componente de una matriz ocupa en cada vista."""

from __future__ import annotations


def _known_stages(stages: list, view_orders: dict[str, int]) -> list[tuple[int, str]]:
    """Las etapas que la vista conoce, `(orden, etapa)` en el orden de la vista."""
    return sorted({view_orders.get(str(s)): str(s) for s in stages if str(s) in view_orders}.items())


def _stage_runs(known: list[tuple[int, str]]) -> list[list[tuple[int, str]]]:
    """Las etapas conocidas agrupadas en tramos contiguos del orden de la vista."""
    runs: list[list[tuple[int, str]]] = []
    for order, stage in known:
        if runs and order == runs[-1][-1][0] + 1:
            runs[-1].append((order, stage))
        else:
            runs.append([(order, stage)])
    return runs


def _view_spans(view_id: str, stages: list, orders: dict[str, dict[str, int]]) -> list[dict]:
    """Un tramo por corrido contiguo que el componente ocupa en una vista."""
    runs = _stage_runs(_known_stages(stages, orders.get(view_id, {})))
    return [
        {"view": view_id, "start_stage": run[0][1], "end_stage": run[-1][1], "start_order": run[0][0], "end_order": run[-1][0]}
        for run in runs
    ]


def component_spans(comp: dict, orders: dict[str, dict[str, int]]) -> list[dict]:
    """Tramos contiguos ocupados por el componente en cada vista: `{view, start_stage, end_stage, start_order, end_order}`.

    Es la misma informacion que los links `occupies` (uno por etapa), agrupada por contiguidad
    en el orden de la vista; una etapa que no esta en la vista no aporta tramo."""
    out: list[dict] = []
    for view_id, stages in (comp.get("stages") or {}).items():
        out.extend(_view_spans(str(view_id), stages or [], orders))
    return out
