---
sldb:
  by: agent
  at: '2026-12-17T05:03:17Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: alert
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-17T02:03:10'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# KimunWorkspaceBridge pierde la respuesta de kimun

_Describe the incoming message with enough evidence to triage._

specIR probó leer desde sldb el veredicto SHACL de kimun con sldb.api.kimun_bridge.KimunWorkspaceBridge(root, kimun_bin=...).client.run(["models","check","--format","json"], cwd=root). Devuelve el código de salida (3 con violaciones, 0 con models list) pero data, envelope y output vienen vacíos (None / ''), así que el contenido no llega. La misma llamada por CLI (kimun models check --format json) entrega el JSON completo en stdout ({ok, error:{data:{violations:[...]}}}). Repro: /tmp/kimun-exp/blog_app (store del blog con kimun/specir.clj), script /tmp/kimun-exp/probe.py. Para specIR el bridge es el camino por el que sldb lee el veredicto de cumplimiento que ahora calcula kimun (kimun-plugin-specir 01947dd: ontología escrita a mano + lectores de stores de sldb + reglas como formas SHACL). Mientras tanto specIR lee el veredicto con kimun doctor por CLI. Nota aparte: sldb.api.kimun_bridge no se exporta desde la raíz de sldb.api.
