---
sldb:
  by: agent
  at: '2026-12-14T19:33:31Z'
  authority: generated
  via: create_document
id: task-surface-muestra-por-item-de-la-composicion-la-descripcion-notas-etiquetas-rotulo-y-atomos-con-filtro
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

# Surface muestra por ítem de la composición la descripción, notas, etiquetas, rótulo y átomos, con filtro por etiqueta

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Pedido de specIR (w6Y:p8, 2026-12-14) para retirar la página del catálogo, comparando src/specir/visual/catalog/sections.py con ScreenCompositionView (a1a65fb37). Del ítem seleccionado surface muestra: (a) descripción, (b) notas, (c) etiquetas como badges y un filtro por etiqueta en el índice, (d) rótulo corto y navegación en el índice, (e) los átomos W5H1 ligados al SpecDoc o a sus nodos. (f) Decidido 2026-12-14 (Claude, delegación de JP): una vista sin spec (solo imagen, mmd o puml en src) se muestra en línea y solo para lectura, con un aviso de que no se edita; no queda fuera. specIR sumará description, notes, tags y label opcionales a cada ítem de CatalogCompositionDoc.

## Scope

_State what is in scope and what is out of scope._

surface/src (ScreenCompositionView y el parser screen-composition), tests vitest con una composición sintética que traiga esos campos; los átomos se leen por la API.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- cd surface && npx vitest run src/workbench/ScreenCompositionView.test.tsx

## Done When

_Name the observable condition that makes the task complete._

Con una composición sintética que trae description, notes, tags, label y una vista solo-src, los tests muestran cada campo del ítem seleccionado, el filtro por etiqueta reduce el índice, los átomos del SpecDoc aparecen y la vista solo-src se ve con su aviso
