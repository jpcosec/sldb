---
sldb:
  by: agent
  at: '2026-12-16T00:57:29Z'
  authority: generated
  via: create_document
id: task-sldb-ofrece-el-linteo-de-la-interfaz-de-un-plugin-sin-docstring-o-con-nombres-genericos-de-sldb-fall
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

# sldb ofrece el linteo de la interfaz de un plugin: sin docstring o con nombres genéricos de sldb falla

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

`sldb plugins lint <módulo>` (y `sldb.api.lint_plugin_interface`) revisa la interfaz de operaciones de un plugin según `docs/architecture/plugins.md` §6: cada función pública (`__all__`) tiene docstring, y ni su nombre ni sus parámetros son genéricos de sldb (`model`, `document`, `doc_id`, `payload`, `create_document`, `apply_batch`, y los nombres de verbos de `sldb.api` que escriben documentos). Sale con código 1 y nombra cada falla; 0 si está limpia.



## Scope

Dentro: el chequeo por AST (sin importar el módulo del plugin), el comando, la función en `sldb.api`, la doc en plugins.md y tests con interfaces sintéticas buenas y malas. Fuera: generar CLI o MCP (es de cada plugin), tocar deskops o specIR.



## Implementation Path

Base: el spike t266 (`/dev/shm/spike-t266/tools/lint_interface.py` en robocop2, 46 líneas, por AST). Va en el componente `stores/packages` junto a la declaración del paquete; el comando en la base `cli` bajo `plugins`; registrar el comando en la taxonomía (`docs/architecture/command-taxonomy.md`) y el nombre nuevo en el contrato de la API.



## Validation

_List the checks required before this task can close._

- tests con interfaces sintéticas: buena → 0; sin docstring, parámetro `payload`, función `create_document` → 1 nombrando cada una
- pasan los tests de la API, la taxonomía, código limpio, capas y ejes

## Done When

_Name the observable condition that makes the task complete._

`sldb plugins lint` existe en main, documentado en plugins.md, con sus tests verdes.
