---
sldb:
  by: agent
  at: '2026-12-13T06:00:58Z'
  authority: generated
  via: create_document
id: task-docs-create-y-fields-update-no-dejan-marcadores-crudos-ni-filas-basura-con-campos-none-listas-vacias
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

# docs create y fields update no dejan marcadores crudos ni filas basura con campos None, listas vacías o dicts tipados

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Que el render y la extracción de sldb manejen bien los casos de la wiki de negocio: rev en None, optrev en None que luego se vuelve a poner por dirección, tabla con lista vacía y dict cuyo tipo es un BaseModel.

## Scope

_State what is in scope and what is out of scope._

Entra: los cuatro casos de la nota 20261121-125747 (y los que liste), reproducidos con un modelo sintético. No entra: el proyecto WebProjects.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/md (render y extracción)

## Validation

_List the checks required before this task can close._

- Tests sintéticos de render y extracción para cada caso de la nota

## Done When

_Name the observable condition that makes the task complete._

Cada caso de la nota tiene un test sintético que falla hoy y pasa con el arreglo; el round-trip render→extracción conserva el dato.
