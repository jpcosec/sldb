---
sldb:
  by: agent
  at: '2026-12-17T19:46:11Z'
  authority: generated
  via: create_document
id: task-un-comando-de-sldb-reescribe-los-source-id-y-target-id-viejos-de-los-relationdoc-a-la-direccion-cano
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

# Un comando de sldb reescribe los source_id y target_id viejos de los RelationDoc a la dirección canónica

## Rationale

_Explain why this task exists or the business driver behind it._

Pregunta de specIR al responder AD08: quién reescribe los RelationDoc ya escritos. Lo hace sldb una vez, no cada consumidor.

## Goal

_Describe the concrete result this task must produce._

Un comando de sldb, sobre normalize_address y format_address, reescribe los extremos viejos de los RelationDoc de un store

## Scope

_State what is in scope and what is out of scope._

Solo source_id y target_id de RelationDoc; sin --apply, informa y no escribe

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/store

## Done When

_Name the observable condition that makes the task complete._

Un store sintético con las cuatro escrituras viejas queda canónico, el grafo es el mismo y correrlo dos veces no cambia nada
