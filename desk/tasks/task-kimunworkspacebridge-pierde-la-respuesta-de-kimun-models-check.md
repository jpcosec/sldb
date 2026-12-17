---
sldb:
  by: agent
  at: '2026-12-17T18:28:38Z'
  authority: generated
  via: create_document
id: task-kimunworkspacebridge-pierde-la-respuesta-de-kimun-models-check
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files: []
pointers:
- 'code:components/sldb/api/kimun_bridge.py::'
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# KimunWorkspaceBridge pierde la respuesta de kimun (models check)

## Rationale

_Explain why this task exists or the business driver behind it._

Alerta de specIR (inbox 20261217-020310): client.run(['models','check','--format','json']) devuelve codigo 3 pero data, envelope y output llegan vacios; por CLI la salida si llega.

## Goal

_Describe the concrete result this task must produce._

La llamada del puente devuelve el mismo contenido que la CLI de kimun para models check

## Scope

_State what is in scope and what is out of scope._

sldb.api.kimun_bridge (KimunWorkspaceBridge y su cliente)

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/api/kimun_bridge.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/store/test_kimun_bridge.py

## Done When

_Name the observable condition that makes the task complete._

Un test con kimun real reproduce la perdida y pasa: el puente entrega el veredicto SHACL completo
