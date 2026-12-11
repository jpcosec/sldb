---
sldb:
  by: agent
  at: '2026-12-11T23:00:30Z'
  authority: generated
  via: create_document
id: task-un-pythonsymboldoc-cuyo-simbolo-desaparecio-queda-marcado-como-perdido-y-no-se-destrackea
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

# Un PythonSymbolDoc cuyo símbolo desapareció queda marcado como perdido y no se destrackea

## Rationale

_Explain why this task exists or the business driver behind it._

JP decidió el 2026-12-11 que el documento no se borra: hoy python sync y stores build lo dejan sin decir que el símbolo ya no existe.

## Goal

_Describe the concrete result this task must produce._

python sync y stores build marcan como perdido el PythonSymbolDoc cuyo símbolo ya no está en el código, lo muestran en stores check como alerta y lo desmarcan si el símbolo vuelve.

## Scope

_State what is in scope and what is out of scope._

Entra: la marca en el modelo, su detección en sync y build, y la alerta. No entra: destrackear ni borrar el documento.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/models/python_symbol_doc.py, src/sldb/selfdoc/planned_document.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/selfdoc

## Done When

_Name the observable condition that makes the task complete._

En un repo sintético, borrar una función deja su documento marcado como perdido y con alerta en stores check; restaurarla quita la marca.
