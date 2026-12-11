---
sldb:
  by: agent
  at: '2026-12-11T23:03:05Z'
  authority: generated
  via: create_document
id: task-un-paquete-declara-sus-modelos-semillas-y-composicion-de-pantalla-y-sldb-los-instala-y-descubre-como
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-el-cli-de-sldb-acepta-verbos-de-un-plugin-pedido-c5-de-deskops
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
from_drawer: desk/drawer/tasks/task-plugins-sobre-sldb-deskops-y-specir.md
---

# Un paquete declara sus modelos, semillas y composición de pantalla, y sldb los instala y descubre como plugin

## Rationale

_Explain why this task exists or the business driver behind it._

specIR repite un instalador genérico (src/specir/install.py en specir) y surface no puede armar una pantalla desde un documento del store, así que el catálogo de specIR sigue siendo código del plugin. El punto de extensión MCP ya existe (`sldb mcp --extension`), pero sin descubrimiento ni contrato declarado.

## Goal

_Describe the concrete result this task must produce._

Un paquete declara modelos, tipos de relación, reglas, notaciones, documentos semilla y (surface) la composición de una pantalla como dato en el store; un comando de sldb lo instala y actualiza diciendo qué cambió, y `sldb mcp` lo descubre por entry points sin --extension a mano. specIR borra install.py y su catálogo se abre desde el documento de composición.

## Scope

_State what is in scope and what is out of scope._

Entra, en DAG: contrato de plugin → generalizar el punto de extensión MCP → migrar specIR → deskops. No entra: que sldb importe a un plugin (la dirección es plugin → sldb.api) ni la CLI de deskops, que sigue existiendo sobre el mismo contrato.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/mcp/extension.py, surface, docs/architecture/surface-is-an-editor-contract.md

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations/test_notations_sync_spec_cli.py tests/mcp

## Done When

_Name the observable condition that makes the task complete._

Un store nuevo queda con modelos y semillas de un plugin usando solo el comando de sldb, specir no tiene install.py, y la pantalla del catálogo de specIR se abre desde un documento del store.
