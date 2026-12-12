---
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T20:27:05'
# open | closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# style.kinds acepta label y la leyenda resuelta lo propaga

_Describe the incoming message with enough evidence to triage._

graph_ui (d8113b4) ya muestra en la leyenda de Specs el label de cada kind cuando llega, pedido por una sesión de MEPU (una leyenda con nombres técnicos como tabla-app-nueva no se entiende). Hoy sldb lo descarta o rechaza: spec_sync_constants.STYLE_KEYS = (fill, stroke, icon) hace que spec_style_kinds tire el label; notations/kind_style.KindStyle tiene extra=forbid sin campo label (ValidationError); styling.PROPERTIES no lo incluye y legend._kind_entry copia el estilo resuelto, así que nunca llega a legend.kinds[]. Pedido: admitir label (texto para la leyenda) en style.kinds de una spec y en KindStyle, y propagarlo como label o title en la entrada de kind de la leyenda resuelta. No es un estilo visual, así que quizá vaya aparte de fill/stroke/icon.
