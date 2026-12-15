---
sldb:
  by: agent
  at: '2026-12-15T03:06:28Z'
  authority: generated
  via: create_document
id: task-la-notacion-valida-layout-rings-ring-field-obligatorio-ring-order-lista-de-strings-y-where-alcanza-c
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

# La notación valida layout rings (ring_field obligatorio, ring_order lista de strings) y where alcanza claves x-* con guion

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota 20261215-000314 (specIR, notación rings), puntos 1 y 3. (1) src/sldb/notations/notation_spec_checks.py acepta layout.style rings pero no exige ring_field ni valida ring_order: con style rings, ring_field es obligatorio (string no vacío) y ring_order, si está, es lista de strings sin repetidos; error claro en otro caso. (3) La gramática where no parsea rutas con claves x-* con guion (extensions.x-clase): un segmento de ruta acepta guiones dentro del nombre.

## Scope

_State what is in scope and what is out of scope._

src/sldb/notations (checks de layout), el parser de where, sus tests.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations

## Done When

_Name the observable condition that makes the task complete._

Una notación rings sin ring_field o con ring_order que no es lista de strings se rechaza; where extensions.x-clase == 'a' selecciona el documento
