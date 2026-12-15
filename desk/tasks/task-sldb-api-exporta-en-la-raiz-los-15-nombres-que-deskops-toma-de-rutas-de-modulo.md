---
sldb:
  by: agent
  at: '2026-12-15T14:13:32Z'
  authority: generated
  via: create_document
id: task-sldb-api-exporta-en-la-raiz-los-15-nombres-que-deskops-toma-de-rutas-de-modulo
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

# sldb.api exporta en la raíz los 15 nombres que deskops toma de rutas de módulo

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Pedido de la sesión de limpieza de deskops (2026-12-15): code_facts, undeclared_frontmatter_keys, find_structural_noise, document_edges, MissingProjectTarget, is_record_text, memoized_project_graph, GraphSnapshot, snapshot_load, linked_rules, rule_graph, resolve_subject, payload_findings, declared_files, indexed_documents pasan a sldb.api.__all__, con su fila en command-taxonomy.md, para que deskops importe solo de la raíz y deje las rutas viejas que sostiene sldb.api.legacy_paths.

## Scope

_State what is in scope and what is out of scope._

components/sldb/api/__init__.py, docs/architecture/command-taxonomy.md, test/components/sldb/api.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/api test/project/test_command_taxonomy.py

## Done When

_Name the observable condition that makes the task complete._

Los 15 se importan de sldb.api y son el mismo objeto que en su módulo dueño; test_api_surface_contract y test_command_taxonomy pasan
