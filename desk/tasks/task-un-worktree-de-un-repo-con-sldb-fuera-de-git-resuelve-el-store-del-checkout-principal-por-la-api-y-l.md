---
sldb:
  by: agent
  at: '2026-12-13T06:00:41Z'
  authority: generated
  via: create_document
id: task-un-worktree-de-un-repo-con-sldb-fuera-de-git-resuelve-el-store-del-checkout-principal-por-la-api-y-l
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

# Un worktree de un repo con .sldb fuera de git resuelve el store del checkout principal por la API y la CLI

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Que sldb resuelva el store de un git worktree que no tiene .sldb propio (repos que ignoran .sldb, como MEPU), en vez de subir a buscar el de una carpeta superior o fallar.

## Scope

_State what is in scope and what is out of scope._

Entra: la resolución de store de open_store y de la CLI cuando la raíz es un worktree sin .sldb y el checkout principal (git rev-parse --git-common-dir) sí lo tiene; con store=None nunca tomar el store de una carpeta superior que no sea el checkout principal del mismo repo. No entra: copiar store.yaml.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/core/store_resolution (o donde open_store resuelve la raíz)

## Validation

_List the checks required before this task can close._

- Test sintético: repo con .sldb ignorado + git worktree add → open_store desde el worktree usa el store del checkout principal

## Done When

_Name the observable condition that makes the task complete._

En un repo sintético que ignora .sldb, un worktree nuevo abre el store del checkout principal por API y CLI.
