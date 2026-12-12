---
sldb:
  by: agent
  at: '2026-12-12T15:35:34Z'
  authority: generated
  via: create_document
id: task-las-notaciones-pueden-pedir-un-circulo-hueco-y-un-glifo-por-tipo-de-nodo-sin-codigo-por-notacion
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

# Las notaciones pueden pedir un círculo hueco y un glifo por tipo de nodo sin código por notación

## Rationale

_Explain why this task exists or the business driver behind it._

La notación BPMN de specIR no puede dibujar el evento de inicio (círculo de trazo fino: SHAPES solo tiene filled-circle y bullseye) ni dar glifo propio a eventos intermedios (timer, message) y tareas tipadas (user, service, script), que caen en el glifo task (nota 20261212-123440-suggestion-formas-que-faltan-para-bpmn-c-rculo-hueco-y-glifos-por-tipo-de-evento-y-tarea).

## Goal

_Describe the concrete result this task must produce._

SHAPES suma una forma circle (hueco) y una notación puede elegir glifo o icono según un atributo del nodo (su tipo) de forma declarativa, sin un if por notación.

## Scope

_State what is in scope and what is out of scope._

Entra: la forma nueva en el mecanismo de notaciones y la selección declarativa de glifo/icono por atributo, con tests sintéticos. No entra: escribir la notación BPMN (es de specIR).

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/notations

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations

## Done When

_Name the observable condition that makes the task complete._

Test: una notación sintética usa circle y asigna glifos distintos a dos nodos según su atributo de tipo; falla sin el cambio.
