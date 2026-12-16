---
sldb:
  by: agent
  at: '2026-12-16T01:26:29Z'
  authority: generated
  via: create_document
id: task-install-package-aplica-la-declaracion-completa-de-un-paquete-en-una-llamada-ruledoc-incluido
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

# install_package aplica la declaración completa de un paquete en una llamada, RuleDoc incluido

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

Hoy instalar un paquete deja el store a medias: no registra RuleDoc (las reglas sembradas no corren hasta un add_model aparte) y la declaración se aplica en dos fases (instalar, fusionar en store.yaml, build_store para trackear semillas). Resultado: `sldb.api.install_package(store, paquete, apply=True)` deja el store listo de una vez: modelos (incluido RuleDoc cuando el paquete siembra reglas), relation types, includes, tags, carpetas y semillas trackeadas.



## Scope

Dentro: install_package y su comando. Fuera: mover la declaración de store.yaml a SQLite (decisión aparte).



## Implementation Path

Origen: nota 20261215-222535 (núcleo de deskops2 armado solo con sldb.api). Tests con stores y paquetes sintéticos, nunca un desk real.



## Validation

_List the checks required before this task can close._

- un paquete sintético con una regla sembrada: tras una sola llamada, la regla corre y rechaza una escritura que la viola
- pasan API, taxonomía, código limpio, capas y ejes

## Done When

_Name the observable condition that makes the task complete._

El hueco ya no existe en sldb main y deskops2 puede quitar su rodeo.
