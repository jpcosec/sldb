---
sldb:
  by: agent
  at: '2026-12-14T20:45:04Z'
  authority: generated
  via: create_document
id: task-un-viewdoc-x-escrito-en-el-texto-de-un-campo-se-expande-a-un-segmento-con-su-proyeccion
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

# Un ![[ViewDoc:x]] escrito en el texto de un campo se expande a un segmento con su proyección

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota desk/inbox/20261211-200305 (antonia-lab): ![[ViewDoc:x]] o ![[SpecDoc:x]] en el texto de un campo queda literal en compose y en segments; solo el trait diagram de un campo produce projection. Debe expandirse a un segmento con source y projection para que una interfaz dibuje el diagrama sin duplicar el hecho.

## Scope

_State what is in scope and what is out of scope._

src/sldb (segments/compose), test con un store sintético.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api

## Done When

_Name the observable condition that makes the task complete._

segments de un documento que trae ![[ViewDoc:x]] en un campo devuelve un segmento con source y projection de esa vista
