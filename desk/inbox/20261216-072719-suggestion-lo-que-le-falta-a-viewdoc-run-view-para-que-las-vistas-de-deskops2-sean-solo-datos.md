---
sldb:
  by: agent
  at: '2026-12-16T10:34:38Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-16T07:27:19'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-16T07:34:35'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Lo que le falta a ViewDoc/run_view para que las vistas de deskops2 sean solo datos

_Describe the incoming message with enough evidence to triage._

deskops2 (R6, deskops main d2ff5b5c7) corre board, task, drawer, inbox y agents con run_view; quedan 562 líneas de Python que solo dan forma al resultado. Lo que obliga a escribirlas:
1. Los edges de una sección devuelven solo ids: hace falta pedir campos del vecino (row_neighbours sin campos).
2. Campos calculados: owner y host salen de los tags owner:/host:; el estado de cada evidencia de cierre (declarada/encontrada).
3. Proyección anidada y joins entre secciones (las fases del board con sus tareas adentro).
4. El orden declarado de las gates no viene en el resultado.
5. La revision de run_view cubre el content_hash del propio ViewDoc: mejorar una vista cambia la revision de todos sus documentos aunque no cambien (rompe el ETag de la UI).
6. Fuentes que no son documentos: runs/subagents/index.jsonl y los agentes vivos (herdr).
Con 1 a 4, las vistas de deskops2 bajarían a unas 220 líneas. El 5 es el más urgente: una UI que usa la revision como ETag recibe conflictos falsos cada vez que se edita un ViewDoc.
