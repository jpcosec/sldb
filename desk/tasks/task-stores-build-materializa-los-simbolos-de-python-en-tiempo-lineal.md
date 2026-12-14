---
sldb:
  by: agent
  at: '2026-12-14T17:13:37Z'
  authority: generated
  via: create_document
id: task-stores-build-materializa-los-simbolos-de-python-en-tiempo-lineal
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
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# stores build materializa los símbolos de Python en tiempo lineal

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

sldb stores build del store propio de sldb, en un clon limpio, tarda horas: genera ~7.200 PythonSymbolDoc (selfdoc python-sync) a ~20 por minuto (robocop2, 2026-12-14; antes de la limpieza de código eran ~2.500). Encontrar dónde se va el tiempo por documento y dejarlo lineal: el costo de materializar y trackear el documento N no puede crecer con los N-1 anteriores. Bloquea el CI de Governance (vsm-enlaces construye el store de sldb).

## Scope

_State what is in scope and what is out of scope._

Medir primero con un caso sintético chico (un paquete generado con 100, 200 y 400 símbolos) el tiempo por documento y su crecimiento; perfilar con cProfile. Arreglar en sldb (selfdoc python-sync, track de documentos, re-hash o re-validación del store por escritura). Sin tocar el desk ni el store real de sldb.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/selfdoc

## Done When

_Name the observable condition that makes the task complete._

Un test o benchmark sintético muestra que el tiempo por símbolo no crece con el tamaño (400 símbolos ≈ 2x el tiempo de 200); stores build de un clon limpio de sldb termina y se informa su tiempo
