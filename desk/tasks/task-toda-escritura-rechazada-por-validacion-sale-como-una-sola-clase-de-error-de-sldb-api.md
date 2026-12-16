---
sldb:
  by: agent
  at: '2026-12-16T01:26:36Z'
  authority: generated
  via: create_document
id: task-toda-escritura-rechazada-por-validacion-sale-como-una-sola-clase-de-error-de-sldb-api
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

# Toda escritura rechazada por validación sale como una sola clase de error de sldb.api

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

Una escritura que rompe el ciclo de vida se rechaza con un pydantic.ValidationError crudo y un tag no declarado con SLDBRuleViolationError: quien consume tiene que atrapar las dos. Resultado: toda escritura rechazada por validación (pydantic, reglas, tags, ciclo de vida) sale como SLDBValidationError (o una subclase), exportada en sldb.api, con el detalle original adentro.



## Scope

Dentro: envolver en la frontera de escritura de la API. Fuera: cambiar los mensajes de los validadores.



## Implementation Path

Origen: nota 20261215-222535 (núcleo de deskops2 armado solo con sldb.api). Tests con stores y paquetes sintéticos, nunca un desk real.



## Validation

_List the checks required before this task can close._

- tests que provocan cada tipo de rechazo y atrapan solo SLDBValidationError
- pasan API, taxonomía, código limpio, capas y ejes

## Done When

_Name the observable condition that makes the task complete._

El hueco ya no existe en sldb main y deskops2 puede quitar su rodeo.
