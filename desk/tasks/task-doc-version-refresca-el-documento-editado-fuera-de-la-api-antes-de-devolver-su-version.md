---
sldb:
  by: agent
  at: '2026-12-14T00:50:27Z'
  authority: generated
  via: create_document
id: task-doc-version-refresca-el-documento-editado-fuera-de-la-api-antes-de-devolver-su-version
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

# doc_version refresca el documento editado fuera de la API antes de devolver su versión

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

sldb.api.doc_version(doc) devuelve la versión del contenido actual del archivo aunque se haya editado fuera de la API, igual que lo que apply_batch contrasta con expected_version, así que reaplicar con la versión leída no da 409. Sin barrer el store entero en cada llamada.

## Scope

_State what is in scope and what is out of scope._

Entra: doc_version y lo que necesite para refrescar solo ese documento (stat de su archivo; si cambió, re-indexarlo como hace refresh_stale, respetando la política declarada y el lock). No entra: cambiar apply_batch ni el barrido de open_store. Viene de la nota 20261213-214930-unclear-doc-version-lee-el-shard-viejo-mientras-apply-batch-barre-antes-de-contrastar-expected-version (graph_ui).

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api
- python tools/check_layers.py

## Done When

_Name the observable condition that makes the task complete._

Un test edita el archivo de un documento sin pasar por la API, lee doc_version y aplica apply_batch con esa expected_version sin 409; doc_version de un documento sin cambios no relee el archivo ni re-indexa; el tiempo de doc_version medido antes y después.
