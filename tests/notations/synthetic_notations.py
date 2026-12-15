"""Notaciones sinteticas propias de los tests: sldb no trae ninguna notacion; cada test
que necesita una la declara aqui, minima para lo que ejercita, y la escribe en su tmp."""

from __future__ import annotations

from pathlib import Path

import yaml

PRESETS: dict[str, dict] = {
    "demo-class": {
        "name": "demo-class", "title": "Demo class", "diagram_type": "class",
        "layout": {"kind": "graph", "direction": "TB"},
        "glyphs": [
            {"id": "package", "model": "SpecNodeDoc", "where": 'collection = "packages"', "shape": "package", "label": "{title}"},
            {"id": "iface", "model": "SpecNodeDoc", "where": 'kind = "interface"', "shape": "class-box", "keyword": "«interface»", "label": "{title}", "compartments": ["data.attributes", "data.methods"]},
            {"id": "abstract", "model": "SpecNodeDoc", "where": 'kind = "abstract"', "shape": "class-box", "label": "{title}", "label_style": "italic", "compartments": ["data.attributes", "data.methods"]},
            {"id": "thing", "model": "SpecNodeDoc", "shape": "class-box", "label": "{title}", "compartments": ["data.attributes", "data.methods"]},
        ],
        "links": [
            {"id": "contains", "relation": "contains", "draw": "nest"},
            {"id": "inheritance", "relation": "inheritance", "target_end": "hollow-triangle"},
            {"id": "realization", "relation": "realization", "line": "dashed", "target_end": "hollow-triangle"},
            {"id": "composition", "relation": "composition", "source_end": "filled-diamond", "target_end": "none",
             "source_label": "{from_multiplicity}", "target_label": "{to_multiplicity}", "label": "{notes}"},
            {"id": "association", "relation": "association", "label": "{notes}"},
            {"id": "aggregation", "relation": "aggregation", "source_end": "hollow-diamond", "target_end": "none",
             "source_label": "{from_multiplicity}", "target_label": "{to_multiplicity}", "label": "{notes}"},
            {"id": "dependency", "relation": "dependency", "label": "{notes}"},
        ],
    },
    "demo-state": {
        "name": "demo-state", "title": "Demo state", "diagram_type": "state", "level": "both",
        "layout": {"kind": "graph", "direction": "LR"},
        "markers": [{"id": "initial", "shape": "filled-circle", "model": "SpecNodeDoc", "where": "has(initial)"}],
        "glyphs": [
            {"id": "composite", "model": "SpecNodeDoc", "where": "nonempty(contains)", "shape": "rounded-container", "label": "{title}"},
            {"id": "state", "model": "SpecNodeDoc", "shape": "rounded-box", "label": "{title}"},
        ],
        "links": [
            {"id": "substate", "relation": "contains", "draw": "nest"},
            {"id": "transition", "relation": "transitions_to", "label": "{notes}"},
        ],
    },
    "demo-component": {
        "name": "demo-component", "title": "Demo component", "diagram_type": "component",
        "layout": {"kind": "graph", "direction": "TB"},
        "glyphs": [
            {"id": "boundary", "model": "SpecNodeDoc", "where": 'kind = "boundary"', "shape": "boundary-box", "label": "{title}"},
            {"id": "entry", "model": "SpecNodeDoc", "where": 'kind = "entry"', "shape": "rounded-box", "label": "{title}"},
            {"id": "node", "model": "SpecNodeDoc", "shape": "box", "label": "{title}"},
        ],
        "links": [
            {"id": "contains", "relation": "contains", "draw": "nest"},
            {"id": "relation", "relation": "*", "label": "{relation_type} {notes}"},
        ],
    },
    "demo-sequence": {
        "name": "demo-sequence", "title": "Demo sequence", "diagram_type": "sequence", "level": "instances",
        "layout": {"kind": "lanes", "direction": "LR"},
        "glyphs": [
            {"id": "actor", "model": "SpecNodeDoc", "where": 'kind = "actor"', "shape": "stick-figure", "label": "{title}"},
            {"id": "participant", "model": "SpecNodeDoc", "shape": "lifeline", "label": "{title}"},
        ],
        "links": [
            {"id": "sync", "relation": "sends", "target_end": "filled-arrow", "label": "{notes}"},
            {"id": "async", "relation": "sends_async", "target_end": "open-arrow", "label": "{notes}"},
            {"id": "return", "relation": "returns", "line": "dashed", "target_end": "open-arrow", "label": "{notes}"},
        ],
    },
    "demo-activity": {
        "name": "demo-activity", "title": "Demo activity", "diagram_type": "activity",
        "layout": {"kind": "graph", "direction": "TB"},
        "glyphs": [
            {"id": "group", "model": "SpecNodeDoc", "where": 'collection = "groups"', "shape": "rounded-container", "label": "{title}"},
            {"id": "start", "model": "SpecNodeDoc", "where": "has(initial)", "shape": "filled-circle", "label": ""},
            {"id": "end", "model": "SpecNodeDoc", "where": "has(final)", "shape": "bullseye", "label": ""},
            {"id": "decision", "model": "SpecNodeDoc", "where": 'kind = "decision"', "shape": "diamond", "label": "{title}"},
            {"id": "action", "model": "SpecNodeDoc", "shape": "rounded-box", "label": "{title}"},
        ],
        "links": [
            {"id": "contains", "relation": "contains", "draw": "nest"},
            {"id": "next", "relation": "next"},
            {"id": "branch", "relation": "branch", "label": "[{notes}]"},
        ],
    },
    "demo-matrix": {
        "name": "demo-matrix", "title": "Demo matrix", "diagram_type": "component_view_matrix",
        "layout": {"kind": "grid"},
        "glyphs": [
            {"id": "stage", "model": "SpecNodeDoc", "where": 'collection = "stages"', "shape": "column-header", "label": "{title}"},
            {"id": "boundary", "model": "SpecNodeDoc", "where": 'kind = "boundary"', "shape": "row-header", "label": "{title}"},
            {"id": "cell", "model": "SpecNodeDoc", "shape": "row-header", "label": "{title}"},
        ],
        "links": [
            {"id": "contains", "relation": "contains", "draw": "nest"},
            {"id": "occupies", "relation": "occupies", "draw": "cell", "label": "{notes}"},
        ],
    },
    "demo-deployment": {
        "name": "demo-deployment", "title": "Demo deployment", "diagram_type": "deployment", "level": "instances",
        "layout": {"kind": "graph", "direction": "LR"},
        "glyphs": [
            {"id": "artifact", "model": "SpecNodeDoc", "where": 'collection = "artifacts"', "shape": "artifact", "label": "{title}", "keyword": "«{kind}»"},
            {"id": "node", "model": "SpecNodeDoc", "shape": "node-box", "label": "{title}", "keyword": "«{kind}»"},
        ],
        "links": [
            {"id": "contains", "relation": "contains", "draw": "nest"},
            {"id": "deploy", "relation": "deploy", "label": "«deploy» {data.label}"},
            {"id": "connection", "relation": "*", "label": "{data.label} {data.protocol}"},
        ],
    },
    "demo-rings": {
        "name": "demo-rings", "title": "Demo rings", "diagram_type": "rings", "level": "both",
        "layout": {"kind": "graph", "style": "rings", "ring_field": "capa", "ring_order": [["0a", "0b"], 1, 2]},
        "glyphs": [
            {"id": "node", "model": "SpecNodeDoc", "shape": "circle", "label": "{title}"},
        ],
        "links": [
            {"id": "relation", "relation": "*", "label": "{relation_type} {notes}"},
        ],
    },
    "demo-reflection": {
        "name": "demo-reflection", "title": "Demo reflection", "diagram_type": "reflection",
        "layout": {"kind": "graph", "direction": "LR"},
        "glyphs": [
            {"id": "boundary", "model": "SpecNodeDoc", "where": 'kind = "boundary"', "shape": "boundary-box", "label": "{title}"},
            {"id": "node", "model": "SpecNodeDoc", "shape": "box", "label": "{title}", "keyword": "«{kind}»"},
        ],
        "links": [
            {"id": "contains", "relation": "contains", "draw": "nest"},
            {"id": "relation", "relation": "*", "label": "{relation_type} {notes}"},
        ],
    },
}

BY_DIAGRAM_TYPE = {spec["diagram_type"]: name for name, spec in PRESETS.items()}


def write_notation(directory: str | Path, key: str) -> Path:
    """Escribe la sintetica `key` (nombre del preset o tipo de diagrama) en `directory`."""
    name = BY_DIAGRAM_TYPE.get(key, key)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{name}.yml"
    path.write_text(yaml.safe_dump(PRESETS[name], allow_unicode=True), encoding="utf-8")
    return path


def write_all(directory: str | Path) -> dict[str, Path]:
    """Escribe todas las sinteticas en `directory`; devuelve `{nombre: ruta}`."""
    return {name: write_notation(directory, name) for name in PRESETS}
