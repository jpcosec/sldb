---
sldb:
  by: agent
  at: '2026-12-16T16:45:26Z'
  authority: generated
  via: create_document
id: task-la-superficie-corre-en-react-19-con-astryx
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

# La superficie corre en React 19 con Astryx

## Rationale

_Explain why this task exists or the business driver behind it._

JP aprobo el 2026-12-16 pasar sldb/surface a React 19 y Astryx; la prueba del ADR mostro que Astryx, React Flow y CodeMirror conviven.

## Goal

_Describe the concrete result this task must produce._

sldb/surface compila, pasa sus tests y se ve con React 19, Astryx (tema stone) y su plugin de build, sin perder lo que hoy hace.

## Scope

_State what is in scope and what is out of scope._

Dependencias, configuracion de vite, montaje del tema y colores de React Flow mapeados a los tokens de Astryx. Fuera: reescribir vistas con componentes de Astryx o maquinas XState.

## Implementation Path

_Outline the expected implementation route or affected surface._

surface/package.json, vite.config, index.html, main, estilos de React Flow; ver docs/architecture/surface-is-an-editor-contract.md seccion Verified.

## Validation

_List the checks required before this task can close._

- surface: npm test, npm run build, captura headless

## Done When

_Name the observable condition that makes the task complete._

npm test y npm run build pasan en surface con React 19 y Astryx, y una captura muestra la superficie con el tema.
