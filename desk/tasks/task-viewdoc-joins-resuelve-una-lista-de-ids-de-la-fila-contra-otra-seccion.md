---
sldb:
  by: agent
  at: '2026-12-17T21:59:15Z'
  authority: generated
  via: create_document
id: task-viewdoc-joins-resuelve-una-lista-de-ids-de-la-fila-contra-otra-seccion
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

# ViewDoc: joins resuelve una lista de ids de la fila contra otra sección

## Rationale

_Explain why this task exists or the business driver behind it._

Decisión de task-tres-expresiones-que-faltan-en-viewdoc (pedido de deskops, R6): lo nuevo son claves de sección del ViewDoc, sin Python del consumidor.

## Goal

_Describe the concrete result this task must produce._

Una sección declara joins: [{over, from_field, section, match, back_by, as, unresolved, complete}]. over es un campo de la fila que es lista de mapeos (cada elemento se enriquece) o self; from_field la lista de ids; section la sección cuyas filas resuelven; match dónde buscar (export_id siempre, más id, name, path, stem y lo que sigue al último ':'); back_by suma después, sin duplicar y por path, las filas cuyo campo vale el id del elemento; unresolved es skip o una entrada {complete: false} más un error en errors de la fila; complete: all marca el elemento completo si todas sus filas lo están

## Scope

_State what is in scope and what is out of scope._

Modelo ViewJoin en components/sldb/models/notation, campo joins en ViewSection, view_joins.py con apply_joins llamado en run_view tras nest_sections, chequeos de sección existente y sin ciclos en view_doc_checks.py; las filas leídas entran en reading.rows para que revision se mueva. Ejemplo: fase p1 con tasks [t1, t9] y t5 con phase p1 -> t1 resuelta, t9 {complete false} con error 'phase task does not resolve: t9', t5 al final; la fase complete false. complete de una tarea es un computed: status = closed o current_node = complete

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/views/view_joins.py, components/sldb/views/run_view.py, components/sldb/models/notation/view_section.py, docs/architecture/views.md

## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/views

## Done When

_Name the observable condition that makes the task complete._

El ejemplo de la fase p1 da exactamente esas filas, el error de t9 y complete false, y un cambio en t5 mueve la revision de la vista
