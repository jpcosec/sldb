---
sldb:
  by: agent
  at: '2026-12-12T11:35:20Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T08:34:40'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T08:35:15'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Pasa a tarea: los 13 nombres restantes en sldb.api.notations'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# sldb.api.notations: 13 nombres que specIR todavía toma de sldb.notations

_Describe the incoming message with enough evidence to triage._

specIR (rama de imports a sldb.api.notations, sobre sldb ff4110981) ya toma de sldb.api.notations todo lo que reexporta 338d2f593. Para cerrar la puerta le faltan, y hoy specir/visual/notation_style.py los sigue importando de sldb.notations: SHAPES, NotationSpec, PaletteSpec, load_notation, notation_palette, check_palette, contrast, resolve_color, ValidationError, InvalidColorError, UnknownIconError, UnknownKindError, UnknownShapeError. Pedido: reexportarlos en sldb.api.notations.
