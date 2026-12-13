---
sldb:
  by: agent
  at: '2026-12-13T04:47:34Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-13T01:44:39'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-13T01:47:25'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Hecho en main 4921122c6: sldb.api.parse_anchor_ref da {kind, source,
  node} para refs de código y de texto, y anchors_covering trae el source de cada
  ancla. graph_ui puede retirar _text_ref_parts.'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# sldb.api parsea una ref de ancla de texto (ruta#sección) como parse_code_ref, y anchors_covering/anchor_status la tratan igual

_Describe the incoming message with enough evidence to triage._

graph_ui c310685 marca texto con record_anchor_from_selection (63fe73bf6). Para que el inspector y la vista Changes lean la fuente de una ref de texto (docs/page.md#Alpha) tras sus guardias, tuvo que partir la ref en ruta y sección con un helper local (_text_ref_parts en workspace_routes.py), porque parse_code_ref solo entiende code:<ruta>::<símbolo>; sin eso anchor_status devolvía lost con source = la ref entera. Pedido: una función pública que parsee cualquier ref de ancla (código o texto) en fuente y nodo, y que anchors_covering y anchor_status devuelvan la fuente correcta para refs de texto. graph_ui retira su helper cuando exista.
