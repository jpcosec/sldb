---
sldb:
  by: agent
  at: '2026-12-15T03:06:44Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-15T00:03:14'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-15T00:06:40'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# notación de anillos: lo que le falta a sldb para declarar piezas.html sin rodeos

_Describe the incoming message with enough evidence to triage._

specIR declaró la notación rings (rama ember/rings, notación con layout {style: rings, ring_field, ring_order}) y graph_ui la dibuja; para que todo piezas.html sea declarable falta en sldb: (1) NotationSpec._check_layout acepta style: rings pero no exige ring_field ni valida ring_order (lista de strings); (2) GlyphSpec no tiene contorno punteado/abierto (el eje estado de piezas.html) y no hay mapeo eje->propiedad por separado: forma y color obligan a un producto cruzado de glifos (16 en el ejemplo); (3) la gramática where no alcanza claves x-* con guion en rutas (extensions.x-clase no parsea); (4) el centro partido 0a/0b no es expresable con ring_field (cada valor es un círculo completo); (5) no hay DiagramType propio para anillos: se usa component y specIR lo marca con metadata.x-notation. Detalle en el reporte de e8-108.
