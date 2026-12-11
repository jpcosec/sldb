---
sldb:
  by: agent
  at: '2026-12-11T02:29:37Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-11-25T14:36:12'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-10T23:29:33'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Resuelto en https://github.com/jpcosec/sldb/commit/49d1910d8: un store
  aplica las RuleDoc del store dueño de un modelo que hereda (origin), una local con
  el mismo nombre gana y la enlazada aplica solo a documentos de modelos heredados
  de ese store (rules.md §3). Las aristas ya se leían enlazadas.'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# C1: aplicar RuleDoc y RelationDoc de un store enlazado

_Describe the incoming message with enough evidence to triage._

Hoy sldb aplica solo las RuleDoc y RelationDoc del store local (docs/architecture/rules.md §3), mientras las ViewDoc ya se leen por enlace (H9). Por eso deskops copia sus reglas de activación y cierre y sus aristas de ciclo de vida a cada desk (deskops/lifecycle.py siembra, desk update copia), y esas copias derivan. Pedido: que las reglas y aristas de un store enlazado (el paquete dueño del modelo) se apliquen en el store que lo enlaza, con la misma resolución que las vistas. Con esto deskops borra la siembra (nodo P02) y las tareas 'advance no derrama reglas' y 'migración a 10 desks'. Plan deskops-plugin-de-sldb (deskops/desk/drawer/plans/deskops-plugin-de-sldb, decisión de JP del 25-11: deskops es un plugin sobre sldb, no una reimplementación).
