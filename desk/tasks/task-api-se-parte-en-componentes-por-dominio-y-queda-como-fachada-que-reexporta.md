---
sldb:
  by: agent
  at: '2026-12-15T09:30:31Z'
  authority: generated
  via: create_document
id: task-api-se-parte-en-componentes-por-dominio-y-queda-como-fachada-que-reexporta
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

# api se parte en componentes por dominio y queda como fachada que reexporta

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Segundo corte de Polylith (docs/architecture/polylith-piloto.md): api es 30 mil líneas, 40 % de sldb, y casi todo depende de ella, así que un cambio en cualquier parte arrastra casi toda la suite. Partirla en componentes por dominio con sus subpaquetes actuales: documents (documents, records), edges (edges, graph), anchors (anchors, code, segments), tags (tags, semantic, matching), rules (rules), views (views, notations), schema (schema, model_create, model_drafts, model_registry), stores (stores, packages, corpus). sldb.api queda como fachada delgada que reexporta lo mismo que hoy (ningún consumidor cambia un import: deskops, specir y graph_ui importan solo de sldb.api). Los nombres de módulo internos pueden cambiar (sldb.api.documents.x pasa a sldb.documents.x, o el que corresponda); los imports internos de sldb se ajustan. Tests movidos por brick. Medir cuántos tests selecciona un cambio en un componente hoja antes y después.

## Scope

_State what is in scope and what is out of scope._

components/sldb/api y los componentes nuevos, sus tests, workspace.toml, pyproject, contracts/layers.toml y tools/check_*.py, docs/architecture/polylith-piloto.md.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q -n 4 test && poly check

## Done When

_Name the observable condition that makes the task complete._

api reexporta exactamente el mismo conjunto de nombres públicos que antes (test que lo compara); poly check verde con los componentes nuevos; la suite entera da los mismos fallos que la base; el .md trae la medición de selección antes y después
