---
sldb:
  by: agent
  at: '2026-12-14T20:45:13Z'
  authority: generated
  via: create_document
id: task-store-yaml-declara-una-raiz-de-codigo-para-anclar-codigo-fuera-de-la-carpeta-del-store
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

# store.yaml declara una raíz de código para anclar código fuera de la carpeta del store

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota desk/inbox/20261211-202759 (antonia-lab): los anclajes code:<ruta>::<nombre> se resuelven relativos a project_root(store) = carpeta padre del store, así que un store en docs/diseno no ancla el código de la raíz del repo. Pedido: un campo opcional en store.yaml (p. ej. code_root) relativo al store.

## Scope

_State what is in scope and what is out of scope._

src/sldb (layout y resolución de anclajes), test con un store en una subcarpeta.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store tests/api

## Done When

_Name the observable condition that makes the task complete._

Un store en una subcarpeta con code_root apuntando a la raíz ancla un símbolo de la raíz y su estado es fresh
