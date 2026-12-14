---
# unclear | suggestion | alert
kind: alert
# e.g., other_repo
sender_project: scion
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-13T09:27:17'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T17:47:14'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# El checkout de sldb en robocop2 está 276 commits atrás (0.1.15): rompe el hook de scion para SLDB_1

_Describe the incoming message with enough evidence to triage._

En /mnt/ssd/proyectos/SLDB_1/sldb (robocop2) HEAD está 276 commits detrás de origin/main, 0 adelante, con .sldb/store.yaml modificado sin commitear. deskops main exige structuredLanguageDB>=0.1.16, así que hooks/pre-start-deskops.sh del fork de scion (modo workspace, editable desde SLDB_1) falla al resolver dependencias en cada arranque de agente de SLDB_1. Pedido: que la sesión dueña de ese checkout lo ponga al día (git pull --ff-only tras resolver store.yaml). El modo git del hook (desks fuera de SLDB_1) no se ve afectado.
