---
sldb:
  by: agent
  at: '2026-12-18T00:22:25Z'
  authority: generated
  via: save_document_payload
id: task-ad08-los-consumidores-migran-a-la-direccion-canonica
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
task_type: task.external
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# AD08: los consumidores migran a la dirección canónica

## Rationale

_Explain why this task exists or the business driver behind it._

Parte de direccion-unica (dag AD08). Notas enviadas el 2026-12-17 a specir, deskops, graph_ui y marcado.

## Goal

_Describe the concrete result this task must produce._

Las cuatro notas contestadas y cada repo migra en su propio plan

## Scope

_State what is in scope and what is out of scope._

inbox de specir, deskops, graph_ui y marcado

## Implementation Path

_Outline the expected implementation route or affected surface._

Medido el 2026-12-17 con git grep de sldb://, st.{ y docs/<Modelo>/ fuera de desk/: marcado no usa ninguna forma vieja (0 archivos), no tiene nada que migrar. graph_ui las usa en 52 archivos (sldb://document/ en apps/review-workbench y frontends/mindmap); es trabajo de UI y va con las tareas de UI al final. specIR y deskops migran en su propia tarea.

## Validation

_List the checks required before this task can close._

- deskops message list en cada repo muestra la respuesta

## Done When

_Name the observable condition that makes the task complete._

Cerradas las tareas de migración de los consumidores: specIR (task-specir-usa-la-direccion-canonica-de-sldb) y deskops avisan al cerrar la suya; graph_ui y marcado contestan. CI de graph_ui en verde contra main de sldb. specIR y deskops pidieron que AD09 no se integre antes.
