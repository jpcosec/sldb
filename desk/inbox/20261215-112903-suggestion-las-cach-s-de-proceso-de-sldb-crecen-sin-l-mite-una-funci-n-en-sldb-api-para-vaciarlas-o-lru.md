---
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-15T11:29:03'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-15T11:29:56'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Las cachés de proceso de sldb crecen sin límite: una función en sldb.api para vaciarlas (o LRU)

_Describe the incoming message with enough evidence to triage._

sldb guarda unas 38 cachés globales de proceso indexadas por la ruta del store (_GRAPHS en edges/project_graph/project_graph_memo.py, _COMPOSED y _LAYERED en store/edge_index/compose.py, _RULES, _SHARDS, _DOC_SECTIONS, _EXTRACTED, _DOC_TAGS, _METADATA, el _PARSED de frontmatter_mapping, _DISK, _COPIES, _LAYERS...). Ninguna tiene tamaño máximo y no hay una función que las vacíe todas.

Efecto medido el 2026-12-15 en deskops: un solo archivo de tests (tests/acceptance/test_review_record.py, 21 tests, un proceso, sin xdist) llega a 1,4 GB de RSS, porque cada test crea un store en una ruta temporal nueva y sus entradas quedan vivas. Dos baterías con -n 4 agotaron los 15 GB del PC y Claude Code las mató. El fixture de deskops (tests/conftest.py, _clear_global_caches_now) vacía a mano solo 4 de las cachés de sldb (runtime_cache, store.io, built_cache, alert_sink), importando módulos internos. Es justo el acoplamiento que deskops acaba de sacar (ahora importa solo de la raíz de sldb.api) y cada caché nueva de sldb lo deja atrás.

No es solo un problema de los tests: un residente o el servidor de graph_ui que atiende varios desks crece igual.

Pedido, en orden de preferencia:
1. Una función en la raíz de sldb.api (por ejemplo forget_process_caches(store=None)) que vacíe todas las cachés de proceso, o solo las de un store, con un test de contrato que falle si aparece una caché global nueva sin registrar.
2. Además, o en su lugar, un tamaño máximo (LRU) para las cachés indexadas por store.
Cuando exista la función, el fixture de deskops pasa a llamar solo a esa.
