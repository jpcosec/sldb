---
# unclear | suggestion
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-09T17:42:31'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-10T16:59:02'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Hecho en 2f29f79c8: con store=None y un graph, sldb abre el store de
  la raíz del grafo y nunca uno de un directorio padre; sin store, referrers da las
  menciones y rewrite_references las reescribe en los archivos. deskops borra su camino
  propio.'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# referrers y rewrite_references para un proyecto sin store

_Describe the incoming message with enough evidence to triage._

deskops 9e00fb92a pasó references.py a sldb.api.referrers y rewrite_references (graph=, excluded_sources=). Un desk sin store todavía (deskops desk install antes de init) solo tiene menciones de prosa del grafo, pero las dos funciones exigen un store, y con store=None open_store busca uno hacia arriba: en un worktree encontró el store del repo que lo contiene y leyó archivos de otro proyecto. deskops dejó para ese caso un camino solo de menciones con mention_hits y rewritten_line (deskops/services/references.py, _Desk.mentions y rewrite_mentions). Pedido: que referrers y rewrite_references acepten un proyecto sin store (raíz + graph: solo menciones, escritura de archivo plano), y que store=None no tome un store de un directorio padre cuando se pasa graph. Con eso deskops borra su camino propio.
