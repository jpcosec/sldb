---
sldb:
  by: agent
  at: '2026-12-17T21:57:47Z'
  authority: generated
  via: create_document
id: task-un-modelo-declara-sus-hooks-de-crear-cambiar-de-estado-y-borrar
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

# Un modelo declara sus hooks de crear, cambiar de estado y borrar

## Rationale

_Explain why this task exists or the business driver behind it._

Pedido de deskops (inbox 20261216-222243), triado en task-triar-las-seis-capacidades.

## Goal

_Describe the concrete result this task must produce._

Declarar un tipo de documento declara sus hooks (definición en docs/spec/abiertos/hooks.md): disparador, condición y efecto, sobre los eventos de sldb.api.events

## Scope

_State what is in scope and what is out of scope._

Declaración en el modelo y su lectura; corre sobre events y SubscriptionDoc. Fuera: el ejecutor de cada efecto, que define quien declara el hook

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/models, components/sldb/stores/events*.py, docs/spec/abiertos/hooks.md

## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/stores

## Done When

_Name the observable condition that makes the task complete._

Un modelo sintético con un hook de creación: crear un documento produce el disparo con su evento, y una condición falsa no lo produce
