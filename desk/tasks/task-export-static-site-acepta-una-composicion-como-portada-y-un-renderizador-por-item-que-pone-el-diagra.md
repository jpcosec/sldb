---
sldb:
  by: agent
  at: '2026-12-14T20:16:20Z'
  authority: generated
  via: create_document
id: task-export-static-site-acepta-una-composicion-como-portada-y-un-renderizador-por-item-que-pone-el-diagra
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

# export_static_site acepta una composición como portada y un renderizador por ítem que pone el diagrama

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Pedido de specIR (w6Y:p8, 2026-12-14) para retirar la página del catálogo. Decidido (Claude, delegación de JP): (a) export_static_site acepta como portada un documento de composición (el formato que surface monta: categories con sus ítems) además de una ViewDoc: las categorías dan el índice y cada ítem su página; el catálogo no se declara dos veces. (b) La página de cada ítem lleva el diagrama dibujado cuando el llamador pasa un renderizador por ítem (callable documento → HTML/SVG en línea); sldb no depende de graph_ui: specIR pasa el modo lector de graph_ui que ya usa (specir.visual.renderers.reader_html, notation-export.mjs). Sin renderizador, la página queda con la ficha y el JSON como hoy.

## Scope

_State what is in scope and what is out of scope._

src/sldb/api/views (export_static_site y sus módulos), tests con un store sintético con una composición y un renderizador falso.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api/test_static_site_export.py

## Done When

_Name the observable condition that makes the task complete._

Un store sintético con una composición se exporta con un índice por categoría y una página por ítem; con un renderizador falso cada página incrusta su salida, sin él no; regenerar da los mismos bytes
