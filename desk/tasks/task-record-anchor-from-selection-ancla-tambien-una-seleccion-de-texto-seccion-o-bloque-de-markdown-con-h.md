---
sldb:
  by: agent
  at: '2026-12-13T04:16:51Z'
  authority: generated
  via: create_document
id: task-record-anchor-from-selection-ancla-tambien-una-seleccion-de-texto-seccion-o-bloque-de-markdown-con-h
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

# record_anchor_from_selection ancla también una selección de texto (sección o bloque de Markdown) con huellas por nodo y la cita, y check_anchors la evalúa igual

## Rationale

_Explain why this task exists or the business driver behind it._

JP decidió que el workspace marca código y texto; con 353beba31 resolve_selection ya resuelve una selección de Markdown a su sección, pero record_anchor_from_selection la rechaza y graph_ui responde 422 (nota 20261213-011539-suggestion-record-anchor-from-selection-ancla-tambi-n-una-selecci-n-de-texto-secci-n-o-bloque-de-markdown-no-solo-c-digo).

## Goal

_Describe the concrete result this task must produce._

Una selección de Markdown se ancla sobre su sección o bloque: record_anchor_from_selection devuelve el bloque de anclaje con ref de texto (docs/page.md#<sección>), huellas del nodo y la cita; record_anchor y check_anchors aceptan ese ref y lo evalúan intact/changed/lost como un símbolo de código. El modelo de ancla es el que ya existe para código (CodeAnchorDoc), generalizado a refs de texto; no un modelo nuevo.

## Scope

_State what is in scope and what is out of scope._

Entra: sldb/api/anchors (record_anchor, resolve_selection, check), el ref de texto, tests sintéticos y el CHANGELOG. Referencia de lectura: kimun (tree-sitter de Markdown, {:in} para bajar a una parte). Sale: la interfaz de graph_ui.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- Test sintético: anclar una selección en una sección Markdown y comprobar intact; editar la sección da changed; borrarla da lost
- Los tests de anchors de código siguen en verde

## Done When

_Name the observable condition that makes the task complete._
