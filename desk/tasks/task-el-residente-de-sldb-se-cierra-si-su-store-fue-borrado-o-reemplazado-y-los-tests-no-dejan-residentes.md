---
sldb:
  by: agent
  at: '2026-12-12T14:39:34Z'
  authority: generated
  via: create_document
id: task-el-residente-de-sldb-se-cierra-si-su-store-fue-borrado-o-reemplazado-y-los-tests-no-dejan-residentes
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

# El residente de sldb se cierra si su store fue borrado o reemplazado, y los tests no dejan residentes vivos

## Rationale

_Explain why this task exists or the business driver behind it._

En robocop2 quedaron unos 40 residentes vivos de corridas de pytest; varios servían stores cuyos directorios ya no existían. Cuando pytest reutiliza la misma ruta (pytest-0, pytest-1), el residente viejo contesta por un store nuevo: specIR vio 'No store index at .../spec-store0/.sldb' y 'the resident ended before the command finished' en stores check (2026-12-12, w6Y:p8). Sin residente el mismo test pasa.

## Goal

_Describe the concrete result this task must produce._

Un residente comprueba en cada pedido que el store que sirve es el mismo con el que arrancó (identidad del directorio o del índice) y, si no, se cierra y el cliente cae a correr en proceso; los fixtures de tests que levantan residentes los paran al terminar.

## Scope

_State what is in scope and what is out of scope._

Entra: la comprobación de identidad en el residente, la caída limpia del cliente y la limpieza en los fixtures de sldb. No entra: cambiar cuándo se arranca un residente.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/resident

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/resident

## Done When

_Name the observable condition that makes the task complete._

Test: arrancar un residente sobre un store, borrar y recrear el store en la misma ruta, y el siguiente comando responde sobre el store nuevo; falla sin el arreglo. Tras la suite de residentes no queda ningún proceso sldb.resident.start de sus stores.
