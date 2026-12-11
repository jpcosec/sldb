---
sldb:
  by: agent
  at: '2026-12-11T23:03:35Z'
  authority: generated
  via: create_document
id: task-proyectar-un-documento-desde-atomos-generar-el-doc-desde-transclusiones-chequearlo-contra-docs-compo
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

# Proyectar un documento desde átomos: generar el doc desde transclusiones, chequearlo contra docs compose y proyectar una sección

## Rationale

_Explain why this task exists or the business driver behind it._

docs compose ya expande transclusiones (src/sldb/cli/commands/links.py:53, src/sldb/links/composer.py), pero falta el comando que genere el documento con cabecera «generado, no editar» hacia el target-identity de una materialization, un chequeo de lo commiteado contra compose, y proyectar solo una sección de un documento mayor (DOC-13 en MEPU).

## Goal

_Describe the concrete result this task must produce._

Un comando proyecta el doc desde la fuente de transclusiones trackeada hacia el destino declarado, un chequeo compara lo commiteado con `sldb docs compose`, y se puede proyectar una sola sección.

## Scope

_State what is in scope and what is out of scope._

Entra: el comando de proyección, el chequeo contra compose y la proyección por sección en sldb. No entra: cambiar el formato de transclusiones ni las materializations de deskops.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/cli/commands/links.py, src/sldb/links/composer.py, src/sldb/cli/parsers/docs2.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/test_rev_optrev_none.py

## Done When

_Name the observable condition that makes the task complete._

Un test proyecta un doc, el chequeo falla si lo commiteado difiere de compose, y una sección sola se proyecta sin tocar el resto del documento.
