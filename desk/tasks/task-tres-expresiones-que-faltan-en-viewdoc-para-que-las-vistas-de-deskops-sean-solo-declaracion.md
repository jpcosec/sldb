---
sldb:
  by: agent
  at: '2026-12-17T19:48:20Z'
  authority: generated
  via: save_document_payload
id: task-tres-expresiones-que-faltan-en-viewdoc-para-que-las-vistas-de-deskops-sean-solo-declaracion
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
task_type: task.decision
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# Tres expresiones que faltan en ViewDoc para que las vistas de deskops sean solo declaracion

## Rationale

_Explain why this task exists or the business driver behind it._

Sugerencia de deskops (inbox 20261217-121236): las vistas siguen con ~650 lineas de Python porque ViewDoc no expresa gates de transicion, join desde ids dentro de una fila y referencias heredadas. Bloquea la tarea R6 de deskops.

## Goal

_Describe the concrete result this task must produce._

Decidir como ViewDoc expresa las tres capacidades, con ejemplo sobre board y task

## Scope

_State what is in scope and what is out of scope._

ViewDoc y run_view

## Implementation Path

_Outline the expected implementation route or affected surface._

Casos que debe cubrir la decisión (ejemplos de la sesión de deskops, 2026-12-17; origen: deskops2/operations/_vistas_forma.py, _gates, _board_phases y _card). 1) Compuertas: une holding, blocked y waiting en una lista, una fila por relación, con precedencia holding > blocked > waiting y en el orden de relaciones declarado; cada fila lleva relation_type, target (lo que sigue al último ':'), condition, holds (viene de holding) y summary (findings[0].what antes de ' | '); agrega gates_holding y gates_total. 2) Join por lista de ids: fase p1 con tasks [t1, t9] da t1 resuelta, t9 con complete false más un error 'phase task does not resolve', y al final, sin duplicar y en orden de ruta, las tareas cuyo campo phase es p1; una tarea está completa si status es closed o current_node es complete, y la fase si todas lo están. 3) Herencia: pills__effective y atoms__effective ya existen; falta resolver cada referencia (id, archivo, ruta o Modelo:id) a su documento, sumar las pills del board que no estén ya, con source task o board, y omitir sin error los átomos que no resuelven.

## Validation

_List the checks required before this task can close._

- Revisar el documento de decision con deskops

## Done When

_Name the observable condition that makes the task complete._

Decision escrita con ejemplo para las tres expresiones y tareas de implementacion creadas por separado
