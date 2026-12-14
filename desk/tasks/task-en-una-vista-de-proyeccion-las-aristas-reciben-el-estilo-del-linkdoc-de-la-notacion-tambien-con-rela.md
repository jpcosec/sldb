---
sldb:
  by: agent
  at: '2026-12-14T21:16:57Z'
  authority: generated
  via: create_document
id: task-en-una-vista-de-proyeccion-las-aristas-reciben-el-estilo-del-linkdoc-de-la-notacion-tambien-con-rela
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

# En una vista de proyección, las aristas reciben el estilo del LinkDoc de la notación, también con relation '*'

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota desk/inbox/20261214-180947-suggestion-notations-validate-no-encuentra-notaciones-del-store-y-las-aristas-de-una-vista-de-proyecci-n-no-reciben-estilo-del-link.md (antonia-lab): en notations view --projection, notation.edges sale None en todas las aristas aunque la notación tenga un LinkDoc con relation '*'; los nodos sí reciben glifo (mapa-de-anillos, wiki-como-sistema).

## Scope

_State what is in scope and what is out of scope._

src/sldb/api/notations (projection_style / with_notation); test con notación sintética con LinkDoc relation '*'.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations

## Done When

_Name the observable condition that makes the task complete._

Cada arista de una vista de proyección trae el estilo del LinkDoc que le corresponde, incluido el comodín '*'
