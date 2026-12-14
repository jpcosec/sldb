---
sldb:
  by: agent
  at: '2026-12-14T19:14:28Z'
  authority: generated
  via: create_document
id: task-stores-build-del-store-de-sldb-tarda-41-minutos-aunque-materializar-simbolos-ya-es-lineal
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

# stores build del store de sldb tarda 41 minutos aunque materializar símbolos ya es lineal

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Con el arreglo lineal de selfdoc (d45105541), un build limpio del store de sldb en robocop2 tardó 2475 s para 5723 símbolos; el benchmark sintético da ~26 símbolos/s, unos 4 minutos. Perfilar el build completo (cProfile sobre un clon) y encontrar qué fase consume el resto: alertas de reglas, índices derivados, otro paso por documento.

## Scope

_State what is in scope and what is out of scope._

Medición y arreglo de la fase que domine, con un test de escala sintético si es por documento.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/selfdoc

## Done When

_Name the observable condition that makes the task complete._

Un perfil del build completo nombra la fase dominante y, tras el arreglo, el build de un clon limpio de sldb baja de 10 minutos
