---
sldb:
  by: agent
  at: '2026-12-13T04:17:19Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-13T01:15:39'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-13T01:17:06'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasa a tarea en el desk de sldb
# conversation thread/message the note came from, e.g. #hilo/1234
---

# record_anchor_from_selection ancla también una selección de texto (sección o bloque de Markdown), no solo código

_Describe the incoming message with enough evidence to triage._

JP decidió que el workspace marca código Y texto (graph_ui docs/decisiones/2026-11-codigo-en-el-workspace.md). Con 353beba31, resolve_selection ya resuelve una selección de Markdown a su sección (docs/page.md#Alpha), pero record_anchor_from_selection la rechaza porque solo graba CodeAnchorDoc de símbolos de código. graph_ui 3078184 responde 422 seleccion_no_anclable en ese caso. Pedido: anclar sobre el nodo de texto resuelto (sección o bloque, bajando con {:in} donde haga falta, como kimun) con huellas por nodo y la cita, en el modelo de ancla que corresponda (AnchorDoc de documento o CodeAnchorDoc generalizado), y que check_anchors lo evalúe igual (intact/changed/lost).
