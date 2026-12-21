---
sldb:
  by: agent
  at: '2026-12-21T23:09:23Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: mepu
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-21T20:09:09'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# El catálogo global se llena de basura y no se repara solo

_Describe the incoming message with enough evidence to triage._

Visto el 2026-12-21 en ~/.sldb/store.yaml (165 entradas): 26 son stores de prueba (deskops-pron/.tmp/t34…, SLDB_1/deskops/.tmp/gov-repro, ~/setup/.tmp/gap2-repro, ~/AntonIA/.tmp/ws-plantilla/…), hay entradas de carpetas que ya no existen (AntonIA/repos/grifo/grifo_chatbot, repos/mepu/mepu_ocs_dev-ing3) y nombres repetidos (demo_chatbots dos veces). Importa porque resolve_link (store/link_path.py) usa el catálogo para encontrar un store por nombre cuando la ruta escrita en el link no existe.

Causas:
1. store_skeleton.py:51 llama a register_project_store en cada stores init: todo store bajo HOME entra al catálogo, sea proyecto o prueba.
2. Las pruebas de deskops y sldb crean stores dentro de HOME sin aislar el catálogo global.
3. Nada saca una entrada: solo stores reconcile --apply a mano.

Propuesta:
- Registrar solo lo que es proyecto: opt-in (--register) o nunca rutas con un segmento .tmp/tmp.
- Aislar el catálogo en las pruebas (HOME o store global en tmp_path).
- Ciclo de autoreparación: al leer el catálogo (resolve_link, stores check, deskops doctor) detectar entradas muertas, nombres repetidos y stores no catalogados; reparar sin preguntar lo inequívoco (borrar muertas, actualizar la ruta de un store movido) y avisar lo ambiguo.
- Para reconocer un store movido hace falta una identidad estable: un id en su store.yaml. Hoy un store movido parece uno muerto más uno nuevo. Caso inminente: JP va a mover casi todos los repos de ~/AntonIA/repos a carpetas por estado (en-cotizacion/, desarrollando/, archivado/).
