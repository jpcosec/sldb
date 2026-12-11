---
sldb:
  by: agent
  at: '2026-12-11T23:03:24Z'
  authority: generated
  via: create_document
id: task-el-proposito-de-cada-hash-del-store-queda-en-un-solo-lugar-y-los-docs-viejos-ya-no-se-contradicen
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
task_type: task.docs
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# El propósito de cada hash del store queda en un solo lugar y los docs viejos ya no se contradicen

## Rationale

_Explain why this task exists or the business driver behind it._

Hoy cada hash se explica en un archivo distinto y conviven versiones viejas (hash_a..hash_d, cascada de tres o cuatro niveles). Nadie puede responder de memoria qué pregunta responde cada hash ni quién lo consume.

## Goal

_Describe the concrete result this task must produce._

Un átomo por hash con su propósito y sus consumidores; la sección del README generada desde esos átomos; docs/architecture/derived-store-boundary.md, docs/atoms/runtime-cache.atom.md y docs/architecture/current-system-overview.md corregidos o retirados, con la decisión de versionar .sldb/core revisada y explícita.

## Scope

_State what is in scope and what is out of scope._

Entra: átomos de hashes, README, los tres docs nombrados y la revisión de la decisión de versionar core/. No entra: cambiar los hashes ni el índice de aristas.

## Implementation Path

_Outline the expected implementation route or affected surface._

README.md, docs/architecture/derived-store-boundary.md, docs/atoms/runtime-cache.atom.md, docs/architecture/current-system-overview.md, src/sldb/store/edge_index/cache_keys.py

## Validation

_List the checks required before this task can close._

- grep -rn 'hash_a\.\.' docs/architecture/current-system-overview.md docs/atoms/runtime-cache.atom.md || true

## Done When

_Name the observable condition that makes the task complete._

Cada hash tiene un átomo con propósito y consumidores, el README lo refleja, y ningún doc vigente usa hash_a..hash_d ni habla de «three-level cascade» o «four hashes».
