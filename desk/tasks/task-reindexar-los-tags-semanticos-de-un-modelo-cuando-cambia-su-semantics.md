---
sldb:
  by: agent
  at: '2026-12-11T23:03:15Z'
  authority: generated
  via: create_document
id: task-reindexar-los-tags-semanticos-de-un-modelo-cuando-cambia-su-semantics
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
from_drawer: desk/drawer/tasks/task-reindexar-tags-semanticos-de-documentos-cuando-cambia-semantics-del-modelo.md
---

# Reindexar los tags semánticos de un modelo cuando cambia su __semantics__

## Rationale

_Explain why this task exists or the business driver behind it._

El shard semántico de un documento se guarda bajo source_hash: si un modelo suma una semántica en __semantics__ (p. ej. TaskDoc suma board.tareas), los documentos con el mismo texto conservan el índice viejo, y ni stores update/build ni reindex_model lo refrescan (src/sldb/store/semantic.py, src/sldb/store/semantic_doc_tags.py).

## Goal

_Describe the concrete result this task must produce._

Una operación en bloque (p. ej. reindex_model con semantics=True o `sldb stores update --semantics`) descarta los shards de un modelo cuyo flatten_model_semantics ya no está contenido en semantic_tags.

## Scope

_State what is in scope and what is out of scope._

Entra: la operación en bloque y su CLI/API. No entra: que deskops tags migrate siga haciendo untrack+track por documento mientras tanto, ni el DAG de padres/equivalencias.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/store/semantic.py, src/sldb/store/semantic_doc_tags.py, src/sldb/store/semantic_doc_contribution.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store/test_semantic_rebuild.py tests/store/test_validation_semantics.py

## Done When

_Name the observable condition that makes the task complete._

Un test suma una semántica a un modelo, corre la operación y los documentos ya indexados aparecen con el tag nuevo sin untrack.
