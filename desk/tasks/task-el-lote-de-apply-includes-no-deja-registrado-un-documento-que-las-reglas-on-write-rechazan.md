---
sldb:
  by: agent
  at: '2026-12-15T19:41:01Z'
  authority: generated
  via: create_document
id: task-el-lote-de-apply-includes-no-deja-registrado-un-documento-que-las-reglas-on-write-rechazan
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

# El lote de apply_includes no deja registrado un documento que las reglas on-write rechazan

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Regresión de 7a8289fb9 (lote de apply_includes), reportada por deskops: un documento rechazado por una regla on-write de nivel error (ej. tag con namespace no declarado, rules/builtin:tag_namespace:undeclared) queda registrado en el índice. Registrando de a uno, check_entering rechazaba antes de escribir y el documento no entraba. En el lote, track_document_file corre dentro de deferring_rules, registra todo, y check_on_write_batch recién después levanta el error. Hacer: fuera de deferring_errors, ningún documento rechazado queda registrado. Preferido: evaluar las reglas on-write del lote antes de escribir nada y, si hay un error bloqueante, levantar SLDBRuleViolationError sin haber registrado ninguno; dentro de deferring_errors (stores build) se registra todo y se juntan los hallazgos, como hoy. Mantener una sola pasada de reglas y una sola reconstrucción de aristas.

## Scope

_State what is in scope and what is out of scope._

components/sldb/stores/apply_includes_batch.py y on_write_gate; tests con corpus sintético.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/stores test/components/sldb/store

## Done When

_Name the observable condition that makes the task complete._

Test: lote con un documento rechazado en el medio levanta el error y ninguno de esos documentos queda en el índice; el mismo lote dentro de deferring_errors registra todo y devuelve el hallazgo; los tests de test_apply_includes_batch siguen pasando; las aristas se siguen reconstruyendo una vez
