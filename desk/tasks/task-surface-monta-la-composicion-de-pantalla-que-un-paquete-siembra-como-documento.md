---
sldb:
  by: agent
  at: '2026-12-13T14:00:41Z'
  authority: generated
  via: create_document
id: task-surface-monta-la-composicion-de-pantalla-que-un-paquete-siembra-como-documento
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

# surface monta la composición de pantalla que un paquete siembra como documento

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Que surface lea una composición de pantalla sembrada por un paquete (documento de un modelo que el paquete registra, como permite 6b0cb0e95) y monte sus editores: el catálogo de specIR (categorías con diagramas, editor de grafo y editor de texto ligado al nodo seleccionado). Nota desk/inbox/20261213-093422-suggestion-surface-abre-la-composici-n-de-pantalla-que-un-paquete-siembra-la-del-cat-logo-de-specir.md. Bloqueada: el formato lo fija el compositor del plan superficie-como-contrato-de-editores, que JP todavía no libera.

## Scope

_State what is in scope and what is out of scope._

sldb/surface (compositor), formato de composición, test con un paquete sintético

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- Test de surface con un paquete sintético que siembra una composición

## Done When

_Name the observable condition that makes the task complete._

Una composición sembrada por un paquete sintético se abre en surface con sus editores, sin código por paquete
