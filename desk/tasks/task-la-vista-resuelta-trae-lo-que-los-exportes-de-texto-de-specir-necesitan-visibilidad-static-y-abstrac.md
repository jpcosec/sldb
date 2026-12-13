---
sldb:
  by: agent
  at: '2026-12-13T03:23:32Z'
  authority: generated
  via: create_document
id: task-la-vista-resuelta-trae-lo-que-los-exportes-de-texto-de-specir-necesitan-visibilidad-static-y-abstrac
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

# La vista resuelta trae lo que los exportes de texto de specIR necesitan: visibilidad, static y abstract de clase, grupos de actividad, profundidad y spans de matriz, y color de fuente

## Rationale

_Explain why this task exists or the business driver behind it._

specIR migra sus exportes de texto (Mermaid, PlantUML, BPMN) a sldb.api.resolve_view y deja su IR; lo que la vista no trae bloquea los exportes de clase, el BPMN del que depende ftcourier y la matriz (nota 20261212-131822).

## Goal

_Describe the concrete result this task must produce._

resolve_view entrega: (1) en los compartimentos de clase, visibility, static y abstract con sus defaults; (2) los groups de actividad (label, tone, detail) como nodos de la vista con su contención; (3) en matriz, el depth de cada fila y los spans por etapa, o la regla escrita de cómo derivarlos de los links occupies; (4) en el style resuelto de un kind, el color de fuente (font) de style.kinds.

## Scope

_State what is in scope and what is out of scope._

Entra: la proyección de la vista resuelta (sldb/api/notations y la resolución de vistas) y sus tests sintéticos, más el CHANGELOG. Sale: los exportes de specIR (los hace specIR), cambiar las notaciones de specIR, y cualquier if por notación: los campos salen de la declaración del modelo de spec.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- Un test sintético por punto, que falla sin el cambio
- Los tests de notaciones y vistas de sldb siguen en verde
- tools/check_layers.py en verde

## Done When

_Name the observable condition that makes the task complete._
