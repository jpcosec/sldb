---
sldb:
  by: agent
  at: '2026-12-14T19:24:00Z'
  authority: generated
  via: create_document
id: task-sldb-exporta-una-composicion-de-vistas-de-un-store-a-un-sitio-html-estatico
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

# sldb exporta una composición de vistas de un store a un sitio HTML estático

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota desk/inbox/20261214-161926-suggestion-exportar-vistas-compuestas-de-un-store-a-un-sitio-html-est-tico-wiki-de-antonia-lab (antonia-lab vía specir): publicar vistas compuestas de un store (portada y pagina-<tipo> con param doc, store docs/diseno/.sldb de antonia-lab) como sitio HTML estático regenerable. Es el mismo 'exportar la composición entera' que specIR pedirá tras su e8-102 para el catálogo. Se apoya en el modo lector estático del contrato de editores (punto 6) y en la composición que surface ya monta (a1a65fb37); no dibuja por notación.

## Scope

_State what is in scope and what is out of scope._

Operación de exportación sobre sldb.api y surface (modo lector estático), test con un store sintético que tenga una portada y una página por tipo.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api

## Done When

_Name the observable condition that makes the task complete._

Un store sintético con una composición se exporta a un directorio de HTML estático con una página por documento enlazada desde la portada, y regenerarlo da el mismo resultado
