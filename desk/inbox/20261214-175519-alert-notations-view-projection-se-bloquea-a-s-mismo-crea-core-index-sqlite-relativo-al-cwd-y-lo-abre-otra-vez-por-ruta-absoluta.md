---
sldb:
  by: agent
  at: '2026-12-14T21:00:04Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: alert
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-14T17:55:19'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T17:59:58'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# notations view --projection se bloquea a sí mismo: crea core/index.sqlite relativo al cwd y lo abre otra vez por ruta absoluta

_Describe the incoming message with enough evidence to triage._

Repro (sldb en 29a7a058c, antonia-lab dev dd26771c): cd docs/diseno && sldb notations view mapa-de-anillos --projection  -> 'Unexpected: database is locked' (exit 1). Igual con --store docs/diseno desde la raíz, y en un checkout recién construido con 'sldb stores build' (538 tracked, 0 missing). Con sqlite3.connect instrumentado, el proceso abre en orden: 'core/index.sqlite' (relativo al cwd, crea docs/diseno/core/index.sqlite de 40 KB, que no está en git), '.sldb/core/index.sqlite' y '/…/docs/diseno/core/index.sqlite' (absoluta, el mismo archivo del primer connect): se bloquea a sí mismo. El índice de una vista de proyección debería ser <store>/core/index.sqlite (layout.py, index_schema.py:37). Bloquea en antonia-lab la tarea del mapa de anillos (vista _vistas/mapa-de-anillos.md, notation component) y la de la wiki en HTML.
