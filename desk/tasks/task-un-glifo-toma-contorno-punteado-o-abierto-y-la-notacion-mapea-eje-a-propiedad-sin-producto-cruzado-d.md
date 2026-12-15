---
sldb:
  by: agent
  at: '2026-12-15T03:06:34Z'
  authority: generated
  via: create_document
id: task-un-glifo-toma-contorno-punteado-o-abierto-y-la-notacion-mapea-eje-a-propiedad-sin-producto-cruzado-d
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# Un glifo toma contorno punteado o abierto y la notación mapea eje a propiedad sin producto cruzado de glifos; anillos con centro partido y tipo de diagrama propio

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota 20261215-000314 (specIR, piezas.html), puntos 2, 4 y 5. Decisiones (delegadas por JP): (2) GlyphSpec suma stroke_style: solid|dashed|open (default solid). La notación suma encodings: lista de {field, property: shape|fill|stroke|stroke_style, map: {valor: token}}, que se aplican sobre el glifo base, para que forma y color por ejes independientes no exijan un glifo por combinación; precedencia glifo explícito > encoding > paleta. (4) ring_order admite como entrada una lista de valores, que se dibujan como sectores de un mismo círculo (el centro 0a/0b es [0a, 0b]); el layout resuelto lleva el índice de anillo y el sector. (5) DiagramType suma rings, para que specIR deje de usar component con metadata.x-notation. Todo como dato en la vista resuelta (sldb no dibuja); graph_ui y specIR consumen.

## Scope

_State what is in scope and what is out of scope._

src/sldb/notations (glyph_spec, notation_spec y checks, resolución de leyenda y layout), diagram_type, command-taxonomy si cambia la API, tests.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations tests/api/test_views.py

## Done When

_Name the observable condition that makes the task complete._

Una notación con dos encodings (shape por un campo, fill por otro) resuelve los 4 estilos combinados con un solo glifo base; stroke_style dashed llega a la vista resuelta; ring_order [[0a,0b],1,2] da sector para 0a y 0b; DiagramType acepta rings
