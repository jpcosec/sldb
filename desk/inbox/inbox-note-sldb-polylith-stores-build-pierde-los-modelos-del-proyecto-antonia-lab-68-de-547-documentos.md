---
# unclear | suggestion | alert
kind: alert
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-15T20:50:13Z'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-15T17:57:59'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# sldb Polylith: stores build pierde los modelos del proyecto (antonia-lab: 68 de 547 documentos)

_Describe the incoming message with enough evidence to triage._

Desde el 15-12 (sldb main en Polylith), en antonia-lab docs/diseno/.sldb: 1) 'sldb stores build/update' con el sldb instalado (uv tool structuredlanguagedb) deja un índice con 68 documentos en 9 modelos; con sldb c24ab8749 el mismo store da 'tracked: 547, models: 23'. Faltan los modelos con model_ref del proyecto (modelos:Termino y demás, cargados con --pythonpath wiki-spec/_construccion). 2) Con ese índice, 'sldb models show Termino --store .sldb --pythonpath wiki-spec/_construccion' responde 'Unknown model target: models/Termino'; tras reconstruir con c24ab8749 responde bien. 3) 'from sldb import StructuredNLDoc' ya no existe en la raíz (ahora sldb.models). 4) El venv /mnt/ssd/proyectos/SLDB_1/.venv: su script sldb falla con 'cannot import name main from sldb.cli'. antonia-lab sigue con sldb fijado en c24ab8749 (PYTHONPATH) para lint-spec hasta que se resuelva.
