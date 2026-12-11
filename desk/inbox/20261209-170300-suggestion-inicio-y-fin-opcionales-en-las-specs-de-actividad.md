---
sldb:
  by: agent
  at: '2026-12-11T23:03:46Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion
kind: suggestion
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-09T17:03:00'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-11T20:03:45'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasa a la tarea task-start-y-end-son-opcionales-en-las-specs-de-actividad-diagramas-que-son-un-lazo
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Inicio y fin opcionales en las specs de actividad

_Describe the incoming message with enough evidence to triage._

Qué pasa: ActivityData exige start y end. En un diagrama que es un lazo (no tiene un primer ni un último paso) eso obliga a elegir dos pasos al azar, y la notación los dibuja como un punto negro y un círculo de fin que no significan nada (o como cajas «start» y «end» si la notación no tiene glifos para initial y final).
Pedido: start y end opcionales; si faltan, no marcar initial ni final y que el layout de carriles tome como raíces los pasos sin entradas (flowRanks ya hace eso).
Origen: una sesión de trabajo en MEPU (heyantonia/mepu), 09-12-2026. Caso: commit db5de2c45 en dev, carpeta specs/rediseno/ (lazo-homologacion-hoy.yml, lazo-homologacion-objetivo.yml, notacion-lazo.yml). Reproducir: sldb stores init --path <dir>; sldb notations sync --notation specs/rediseno/notacion-lazo.yml --store <dir>/.sldb; sldb notations sync --notation lazo --spec <cada spec> --store <dir>/.sldb; SLDB_STORE=<dir>/.sldb graph-ui <puerto>; abrir /specs/notation.
