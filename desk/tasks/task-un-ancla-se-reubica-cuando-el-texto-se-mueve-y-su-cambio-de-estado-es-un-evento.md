---
sldb:
  by: agent
  at: '2026-12-17T21:58:03Z'
  authority: generated
  via: create_document
id: task-un-ancla-se-reubica-cuando-el-texto-se-mueve-y-su-cambio-de-estado-es-un-evento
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

# Un ancla se reubica cuando el texto se mueve y su cambio de estado es un evento

## Rationale

_Explain why this task exists or the business driver behind it._

Pedido de deskops (inbox 20261216-222243), triado en task-triar-las-seis-capacidades.

## Goal

_Describe the concrete result this task must produce._

Un ancla cuyo texto se movió dentro del archivo se reubica (selector de cita con prefijo y sufijo de Web Annotation) en vez de quedar lost, y el paso entre intact, changed y lost sale en sldb.api.events como sldb.anchor.<estado>

## Scope

_State what is in scope and what is out of scope._

components/sldb/anchors y events; sin cambiar la forma en que se declara un ancla

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/anchors/anchor_comparison.py, components/sldb/stores/events*.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/anchors

## Done When

_Name the observable condition that makes the task complete._

Mover una sección ancla deja el ancla intact con su nueva ubicación; editar el texto anclado produce un evento sldb.anchor.changed
