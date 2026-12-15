"""Constantes de las notaciones: vocabulario cerrado de enumeraciones, formas y relaciones."""

from __future__ import annotations

import re

# el link comodin: dibuja toda relacion que ningun otro link de la notacion nombre
ANY_RELATION = "*"

DRAW_KINDS = ("line", "nest", "lane", "cell", "axis")
LINE_KINDS = ("solid", "dashed", "dotted")
TERMINALS = (
    "none", "open-arrow", "filled-arrow", "hollow-triangle", "filled-triangle",
    "hollow-diamond", "filled-diamond", "filled-circle", "hollow-circle", "bar", "crowfoot",
)
LEVELS = ("types", "instances", "both")
STROKE_STYLES = ("solid", "dashed", "open")
ENCODING_PROPERTIES = ("shape", "fill", "stroke", "stroke_style")

# formas primitivas que una superficie sabe dibujar, entre ellas cylinder (bases de datos
# y almacenamiento), queue (cola: cilindro horizontal), cloud (servicio externo), package
# (la carpeta con pestana), note (nota con esquina doblada) y circle (circulo hueco, solo
# el trazo; distinto de filled-circle y de bullseye)
SHAPES = (
    "artifact", "boundary-box", "boundary-lifeline", "box", "bullseye", "circle", "class-box", "column-header",
    "diamond", "filled-circle", "lifeline", "node-box", "rounded-box", "rounded-container", "row-header",
    "stick-figure", "cylinder", "queue", "cloud", "package", "note",
)
LAYOUT_KINDS = ("graph", "tree", "lanes", "grid", "axis", "manual", "partition-lanes")

# relaciones que cada tipo de diagrama emite al sincronizar (`sldb_sync.spec_edges` mas
# `contains`); None = relaciones libres, no se comprueban
KNOWN_RELATIONS: dict[str, frozenset[str] | None] = {
    "class": frozenset({"inheritance", "realization", "composition", "aggregation", "association", "dependency", "contains"}),
    "state": frozenset({"transitions_to", "contains"}),
    "sequence": frozenset({"sends", "sends_async", "returns", "contains"}),
    "activity": frozenset({"next", "branch", "contains"}),
    "component_view_matrix": frozenset({"occupies", "contains"}),
    "component": None,
    "deployment": None,
    "reflection": None,
    "rings": None,
}

_NAME = re.compile(r"^[a-z0-9][a-z0-9-]*$")
_ID = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
