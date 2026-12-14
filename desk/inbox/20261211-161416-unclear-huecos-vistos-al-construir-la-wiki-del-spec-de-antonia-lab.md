---
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-11T16:14:16'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T17:46:18'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# huecos vistos al construir la wiki del spec de antonia-lab

_Describe the incoming message with enough evidence to triage._

sldb (desde antonia-lab, wiki del spec): 1) models show --format json no expone docstring, required, tipo completo por campo, __reference_models__ ni atributos de clase como __vsm__; 2) el índice y las vistas no proyectan listas de objetos ni dicts; 3) notations view --projection devuelve JSON de nodos y aristas, no un spec que specir renderice (hubo que usar notations from-graph, que no admite where); 4) en una plantilla, la última sección rev,markdown antes de cuerpo se traga el cuerpo al releer; 5) docs replace/update son ambiguos cuando el mismo nombre existe en dos modelos (Termino:lint-del-spec y Componente:lint-del-spec); 6) docs delete se cuelga sin --yes y no acepta Modelo/nombre; 7) docs list y docs show no aceptan --model; 8) ids de sección estables (ver docs/requests/anchoring-surface-proposal.md).
