---
sldb:
  by: agent
  at: '2026-12-12T15:35:27Z'
  authority: generated
  via: create_document
id: task-facts-de-codigo-ts-js-rutas-de-router-jsx-route-path-y-element-y-enlaces-link-navlink-con-su-to-lite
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

# Facts de código TS/JS: rutas de router JSX (Route path y element) y enlaces Link/NavLink con su to literal

## Rationale

_Explain why this task exists or the business driver behind it._

specIR extrae pantallas y navegación de un frontend React y hoy no puede saber qué componente sirve cada ruta: <Route path element> y <Link to> no dejan ningún hecho (nota 20261212-123447-suggestion-facts-de-c-digo-rutas-de-router-jsx-route-path-element-link-to).

## Goal

_Describe the concrete result this task must produce._

code_facts emite un hecho por <Route> (path, componente del element, archivo y línea) y por <Link>/<NavLink> (to literal, archivo y línea), de forma genérica para elementos JSX con atributos literales, sin nombrar a ningún consumidor.

## Scope

_State what is in scope and what is out of scope._

Entra: el extractor TS/JS de sldb y sus tests con un frontend sintético. No entra: resolver rutas dinámicas o construidas en tiempo de ejecución.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/code

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/code

## Done When

_Name the observable condition that makes the task complete._

Test sintético con un router de react-router: los facts listan cada Route con path y componente, y cada Link con su to; falla sin el cambio.
