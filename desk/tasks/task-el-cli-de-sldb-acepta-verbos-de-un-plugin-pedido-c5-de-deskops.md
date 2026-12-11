---
sldb:
  by: agent
  at: '2026-12-11T02:30:49Z'
  authority: generated
  via: create_document
id: task-el-cli-de-sldb-acepta-verbos-de-un-plugin-pedido-c5-de-deskops
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files: []
pointers:
- doc:InboxNoteDoc:20261125-143731-suggestion-c5-punto-de-extensi-n-del-cli-de-sldb-para-los-verbos-de-un-plugin
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# El CLI de sldb acepta verbos de un plugin (pedido C5 de deskops)

## Rationale

_Explain why this task exists or the business driver behind it._

deskops mantiene un CLI paralelo de 108 comandos; sldb mcp ya acepta --extension y el CLI no (nota 20261125-143731).

## Goal

_Describe the concrete result this task must produce._

Un punto de extensión del CLI de sldb, equivalente a sldb mcp --extension, por el que un paquete registra sus verbos (advance, closeout, dispatch, review).

## Scope

_State what is in scope and what is out of scope._

Entra: el mecanismo de registro en el parser de sldb, su doc y su test con un plugin sintético. Sale: migrar los verbos de deskops (es de deskops).

## Implementation Path

_Outline the expected implementation route or affected surface._

Leer docs/architecture/mcp.md (--extension) y cli/parser.py; declarar el plugin como ya lo hace mcp.

## Validation

_List the checks required before this task can close._

- test del registro con un plugin sintético

## Done When

_Name the observable condition that makes the task complete._

sldb <verbo> corre el verbo que registra un paquete sintético, con --help y la taxonomía al día.
