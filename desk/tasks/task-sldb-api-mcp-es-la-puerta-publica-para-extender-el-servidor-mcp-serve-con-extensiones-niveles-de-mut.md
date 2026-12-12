---
sldb:
  by: agent
  at: '2026-12-12T11:08:48Z'
  authority: generated
  via: create_document
id: task-sldb-api-mcp-es-la-puerta-publica-para-extender-el-servidor-mcp-serve-con-extensiones-niveles-de-mut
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

# sldb.api.mcp es la puerta pública para extender el servidor MCP: serve con extensiones, niveles de mutabilidad, registry, paging y los cambios

## Rationale

_Explain why this task exists or the business driver behind it._

specIR (specir/src/specir/mcp_extension.py) extiende el servidor MCP importando módulos internos: sldb.mcp.server (serve con extensions= y el _tool_manager), sldb.mcp.mutability.READ, sldb.mcp.registry.READ_ONLY, sldb.mcp.paging (DEFAULT_LIMIT, page) y sldb.mcp.changes (AssertEdge, BatchChange, CreateDocument, UpdateDocument). Lo pidió la sesión de specIR el 2026-12-12; es la misma forma que sldb.api.notations (338d2f593).

## Goal

_Describe the concrete result this task must produce._

sldb.api.mcp reexporta lo que una extensión del servidor MCP necesita, con una función pública para ajustar la descripción de una herramienta en vez de tocar _tool_manager, documentado en la taxonomía de la API.

## Scope

_State what is in scope and what is out of scope._

Entra: la reexportación pública, una función para anotar la descripción de una herramienta registrada, la taxonomía y un test que importe todo desde sldb.api.mcp. No entra: el patrón de plugins ni la taxonomía fastmcp completa, que siguen su propia decisión.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/mcp.py, src/sldb/mcp/server.py, docs/architecture/command-taxonomy.md

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/mcp tests/test_command_taxonomy.py

## Done When

_Name the observable condition that makes the task complete._

Un test importa desde sldb.api.mcp todo lo que hoy usa specir/src/specir/mcp_extension.py y anota la descripción de propose_changes sin tocar atributos privados; test_api_matches_the_document pasa.
