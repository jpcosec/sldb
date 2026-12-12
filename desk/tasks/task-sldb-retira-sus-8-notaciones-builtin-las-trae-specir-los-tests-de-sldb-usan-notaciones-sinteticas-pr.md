---
sldb:
  by: agent
  at: '2026-12-12T15:12:06Z'
  authority: generated
  via: create_document
id: task-sldb-retira-sus-8-notaciones-builtin-las-trae-specir-los-tests-de-sldb-usan-notaciones-sinteticas-pr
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

# sldb retira sus 8 notaciones builtin: las trae specIR; los tests de sldb usan notaciones sintéticas propias

## Rationale

_Explain why this task exists or the business driver behind it._

specIR f6a97da es dueño de activity, component-view-matrix, component, deployment, reflection, statechart, uml-class y uml-sequence y las siembra con specir install (decisión 2026-11-25: las notaciones son contenido de specIR). sldb las sigue trayendo en src/sldb/notations/builtin/ y en builtin_notations()/DEFAULT_NOTATIONS (nota 20261212-121122-suggestion-specir-ya-es-due-o-de-las-ocho-notaciones-uml-sldb-puede-retirar-sus-builtin).

## Goal

_Describe the concrete result this task must produce._

sldb no trae notaciones de ningún estándar: se borra src/sldb/notations/builtin/ y lo que solo existía para cargarlas; el mecanismo de notaciones queda, y sus tests usan notaciones sintéticas declaradas en el propio test.

## Scope

_State what is in scope and what is out of scope._

Entra: borrar los YAML builtin y su carga, decidir qué queda de builtin_notations/DEFAULT_NOTATIONS en sldb.api.notations (vacío o retirado, anotado en CHANGELOG como cambio para consumidores), pasar los tests de sldb a fixtures sintéticas. No entra: las clases de spec por tipo de diagrama (AnyDiagram, siguen en sldb), ni tocar specIR o graph_ui. Ningún código ni test de sldb nombra a specIR.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/notations, src/sldb/api/notations, tests/notations

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations tests/test_command_taxonomy.py

## Done When

_Name the observable condition that makes the task complete._

grep de 'uml-class\|statechart\|uml-sequence' en src/sldb sin resultados fuera de las clases de spec; la suite de notaciones de sldb pasa con notaciones sintéticas; CHANGELOG avisa a los consumidores que siembren las notaciones con specir install.
