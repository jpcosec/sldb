---
sldb:
  by: agent
  at: '2026-12-18T06:40:20Z'
  authority: generated
  via: create_document
id: task-annotationdoc-anotar-cualquier-documento-del-store-segun-w3c-web-annotation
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
closeout_evidence:
- tests
- commit
---

# AnnotationDoc: anotar cualquier documento del store según W3C Web Annotation

## Rationale

_Explain why this task exists or the business driver behind it._

Pedido de graph_ui (inbox 2026-12-18): anotar un diagrama o un nodo desde la vista Specs y guardarlo en el store. sldb no tiene modelo de anotación; CommentDoc de deskops es solo para tareas.

## Goal

_Describe the concrete result this task must produce._

Un AnnotationDoc del núcleo de sldb que sigue W3C Web Annotation: target (ref de cualquier documento, con selector opcional de campo o cita), body en Markdown, creator, created, motivation y estado abierto o resuelto, con su arista hacia el target. Se crea y se listan las anotaciones de un target por la API de sldb y por sldb serve, documentado en /api-doc.

## Scope

_State what is in scope and what is out of scope._

components/sldb (modelo, operación de la API), bases/sldb/cli/serve (POST para crear y GET para listar por target), docs/architecture. Sin UI.

## Implementation Path

_Outline the expected implementation route or affected surface._

1) Leer anchoring.md y enlaces-del-texto-como-aristas.md (que ya cita Web Annotation) y reusar su forma de selector. 2) Modelo y validadores. 3) Operaciones de la API y rutas de serve en tablas documentadas. 4) Tests: crear, listar por target, rechazar un target inexistente.

## Validation

_List the checks required before this task can close._

- PYTHONPATH=$PWD/components:$PWD/bases python -m pytest -q test -k annotation

## Done When

_Name the observable condition that makes the task complete._

Una anotación creada por sldb serve sobre un SpecNodeDoc se lista por su target, aparece como arista en el grafo y un target inexistente se rechaza; las rutas están en /api-doc.
