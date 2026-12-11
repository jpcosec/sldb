---
sldb:
  by: agent
  at: '2026-12-11T23:00:31Z'
  authority: generated
  via: create_document
id: task-la-specdoc-local-de-docs-models-py-se-borra-o-hereda-de-la-specdoc-integrada-en-sldb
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
atoms:
- atom-decisiones-de-jp-del-2026-12-11-sobre-seis-tareas-de-decision-de-sldb
---

# La SpecDoc local de docs/models.py se borra o hereda de la SpecDoc integrada en sldb

## Rationale

_Explain why this task exists or the business driver behind it._

JP decidió el 2026-12-11 que queda la SpecDoc integrada (src/sldb/models/notation/spec_doc.py); dos clases con el mismo nombre chocan en el registro de modelos.

## Goal

_Describe the concrete result this task must produce._

docs/models.py deja de declarar su propia SpecDoc: la borra si nada la usa, o la reemplaza por una subclase de la integrada con otro nombre.

## Scope

_State what is in scope and what is out of scope._

Entra: docs/models.py, el registro del store de docs y los documentos que la usan. No entra: cambiar la SpecDoc integrada.

## Implementation Path

_Outline the expected implementation route or affected surface._

docs/models.py, src/sldb/models/notation/spec_doc.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store

## Done When

_Name the observable condition that makes the task complete._

Solo hay una clase registrada como SpecDoc y stores check del store de docs pasa.
