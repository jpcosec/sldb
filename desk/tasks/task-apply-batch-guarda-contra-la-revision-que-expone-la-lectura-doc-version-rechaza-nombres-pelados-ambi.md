---
sldb:
  by: agent
  at: '2026-12-13T03:59:51Z'
  authority: generated
  via: create_document
id: task-apply-batch-guarda-contra-la-revision-que-expone-la-lectura-doc-version-rechaza-nombres-pelados-ambi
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

# apply_batch guarda contra la revisión que expone la lectura (doc_version), rechaza nombres pelados ambiguos, y sldb.api reexporta SLDBStoreError, SLDBValidationError, RelationDoc y doc_version

## Rationale

_Explain why this task exists or the business driver behind it._

Nota de graph_ui 20261213-004735-unclear-apply-batch-con-expected-source-hash-no-casa-con-la-revisi-n-de-bytes-que-ve-un-consumidor-y-faltan-nombres-en-sldb-api: toda edición del workspace daba 409 y un id pelado tomaba el homónimo de otro modelo.

## Goal

_Describe the concrete result this task must produce._

apply_batch acepta expected_version (doc_version); un nombre pelado que dos modelos trackean se rechaza pidiendo Model/name; sldb.api reexporta los cuatro nombres.

## Scope

_State what is in scope and what is out of scope._

Entra: batch_prevalidate, sldb.api, la taxonomía y el CHANGELOG. Sale: cambiar find_doc para el resto de operaciones.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- tests/api/test_apply_batch_revision_and_homonyms.py falla sin el cambio y pasa con él

## Done When

_Name the observable condition that makes the task complete._
