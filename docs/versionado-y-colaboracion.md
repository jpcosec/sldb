# Versionado y colaboración en sldb serve

Investigación previa al protocolo de edición concurrente (modelo ProseMirror collab):
una autoridad central que acepta/rebasa según versión. Este documento responde con
evidencia del código actual; no implementa el protocolo.

## 0. Estado del transporte hoy (2026-09-21, rama main)

- Lectura: `GET /health /schema /graph /document?id= /document/ir?id= /edges/* /graph/* /models /lint /semantic-export`.
- Escritura (todos bajo `SAVE_LOCK`, optimistic-lock por payload): `POST /save` (single + batch),
  `POST /docs/create|track|untrack`.
- `/save` usa control optimista por `expected`: el cliente manda el payload que cree que hay
  (`save_plan.update_target`: `existing.payload != expected -> 409`). Detecta el conflicto pero
  no lo resuelve: el segundo cliente debe recargar y rehacer su edición.

## 1. Qué hay hoy (inventario con evidencia)

### Hashes del store (`components/sldb/store/hashing.py`, `store/ops.py`, `store/documents_hash.py`)

| hash | firma | donde vive | cuando rota |
|---|---|---|---|
| `store_hash` (alias deprecado `hash_a`) | root de todo el store: SHA-256 de `[{name, model_hash}]` ordenado (`hash_models_layer`) | store index | cualquier write en cualquier modelo |
| `model_hash` (alias deprecado `hash_b`) | por modelo: SHA-256 de `[{name, source_hash, content_hash}]` ordenado (`hash_document_entries`, order-independent) | models index | cualquier write de cualquier doc del modelo |
| `source_hash` (alias deprecado `hash_c`) | contenido: SHA-256 del texto markdown (`hash_text`) | documento shard | cualquier reescritura del archivo |
| `content_hash` (alias deprecado `hash_d`) | campos: SHA-256 del JSON del payload extraído, claves ordenadas (`hash_payload`/`hash_fields`) | documento shard | solo cuando cambian los campos |

Los cuatro valores conservan su nombre viejo (`hash_a`..`hash_d`) como alias de lectura:
un store viejo sigue cargando y la primera escritura, o `sldb stores migrate-hashes`,
reescribe las claves nuevas. Los valores no cambian con el renombre.

`hash_d` es **función pura del payload**: `hash_payload(codec.extract(model, markdown))`.
Dos prints del mismo payload → mismo `hash_d`; un cambio de campo lo rota siempre. Se calcula en
`ops.track_document` y en `payload_save_steps.write_rendered_document`.

### Journal: retirado el 2026-11-04

El journal (un YAML por write en `.sldb/runtime/journal/`, encadenado por hash) fue retirado:
`.sldb/core/` se versiona entero y el pasado del árbol es la historia de git de sus shards
(`sldb docs history <doc>`, `git log -- .sldb/core/`). Ninguna escritura lo produce,
`sldb stores migrate-layout` borra el que un store tenía; el comando journal se quitó el 2026-11-30
([architecture/journal-authority.md](architecture/journal-authority.md)).

### Pasos de una escritura (`payload_save_steps.py` + `payload_save.py`)

`save_document_payload`: render (`render_checked`: render + roundtrip obligatorio) →
`write_rendered_document` (escribe `.md`, recalcula `hash_c`/`hash_d` al shard) →
`save_document_indexes` (bajo `store_lock`: shard, `hash_b`, semantic/sections/edges rebuild,
`cascade_hash_a`) → `record(...)` al journal con todo el before/after.

`payload_diff.changed_paths`/`field_label` ya nombran los campos cambiados entre dos payloads
(eso alimenta `entry.field` del journal). `payload_path_writing` ya tiene `deep_get/deep_set/deep_delete`.

## 2. Respuestas con evidencia

### (a) ¿Existe un «número de versión por documento» que sirva como «la versión que el cliente tiene»?

**No existe ningún contador ni versión entera por documento.** No hay campo version en
`DocumentEntry`, ni en `RuntimeDocument`, ni en el documento shard.

**El token que cumple el rol sin inventar nada es `hash_d`** (la firma de los campos):

- Es una función pura del payload → dos clientes con el mismo payload tienen la misma versión;
  el `expected` de hoy (comparación de payloads) coincide exactamente con comparar `hash_d`.
- Ya vive en el documento shard, ya rota en cada write, ya está _before/after_ en el journal.
- El cliente no necesita calcularlo: el servidor lo expone y el cliente lo devuelve tal cual.
- `hash_c` también sirve (firma del contenido) pero es más débil: depende del markdown como bytea,
  no de los campos; un re-render con otro template lo rota sin cambio semántico. `hash_d` es la
  firma semántica y la que alinea con la semántica actual de `/save`.

### (b) ¿El journal permite INVERTIR una escritura o solo auditarla?

**Hoy solo audita.** Evidencia:

- `verify_chain` solo valida la cadena; `read_entries` solo lista. No existe
  función de replay ni de `apply` inverso.
- Para `save_document_payload` la entrada **sí** trae `previous_value` (el payload completo
  anterior) y `hash_d_before`; un single-step undo es *posible a mano* (re-save de
  `previous_value`), pero nada lo ejecuta.
- Para `create_document`/`track_document_file`/`untrack_document` **no alcanza**: `create` y
  `track` no registran payload previo, `untrack` registra solo hashes before (el contenido del
  shard borrado no está en el journal; solo sobrevive el `.md` en disco).
- El journal es opcional (`SLDB_JOURNAL_OFF=1`): no puede ser fuente de verdad del estado.

Conclusión: el journal es **log de auditoría** (quién, qué, antes/después, encadenado y
verificable); habilita undo de un solo paso solo para saves completos, reconstruyendo
manualmente desde `previous_value`, pero no reconstruye estados arbitrarios del store.

### (c) ¿Qué falta para que `/save` acepte `{doc, base_version, changes}`?

Ya existe casi todo; faltan tres piezas pequeñas en el transporte:

1. **Leer la versión actual del doc en el handler de save**: `doc_hashes(store_path, model, doc)`
   (shard) da `hash_d` barato — de hecho hoy se podría comparar `base_version` contra el
   `payload` ya cargado por `load_runtime_documents`. Necesita: comparar
   `base_version != current_hash_d` y en ese caso responder 409 **con el doc completo actual**
   (`serialize_document` + `version`), que ya existe tras esta ronda.
2. **Aplicar `changes` como parches de campos**: el transporte puede resolver `changes`
   = lista de `{op: set|delete, path, value}` contra el payload base del cliente usando
   `deep_set`/`deep_delete`, y luego escribir con `save_document_payload` (render+roundtrip
   ya garantizado). El `field` del journal ya se deduce con `payload_diff`.
3. **Responder la versión resultante**: `hash_d_after` del shard (o del journal del write),
   para que el cliente rebase sin recargar. Hoy `/save` responde `{ok, doc}` sin versión.

Nada del motor del store cambia: sigue siendo `save_document_payload` + journal. El modo
actual `{doc, payload}` (sin `base_version`) debe seguir funcionando (compatibilidad).

## 3. Implementado en esta ronda (solo aditivo)

- `sldb.api.documents.serialize_document` (contrato compartido) ahora emite
  `"version": <hash_d del documento>` — leído del shard vía `api.documents.doc_hashes`.
  Única clave nueva; shape existente intacta.
- Como consecuencia, la versión aparece en:
  - `GET /graph` → cada documento trae `version`.
  - `POST /docs/create|track` (doc recién escrito) y `POST /docs/untrack`
    (versión capturada antes de borrar el shard; bug de orden detectado y corregido por test).
- `GET /document` / `GET /document/ir` **no** incluyen `version`: su envelope lo serializa
  `_flat()` en `bases/sldb/cli/serve/document_routes.py`, archivo de otro agente en curso
  (fuera de mi alcance). El cliente del protocolo la toma de `/graph` o de la respuesta de
  los writes; pendiente de coordinar con el dueño de esa ruta.
- Tests: `test/bases/sldb/cli/test_serve.py` +25 (lifecycle completo con versión, rotación de `version`
  tras un `/save`, contratos de error 400/404/409/422).

## 4. Propuesta concreta de protocolo (vuelta siguiente)

```jsonc
// Cliente -> servidor
POST /save
{ "doc": "atom-x",
  "base_version": "<hash_d que el cliente tiene>",
  "changes": [ {"op": "set", "path": "title", "value": "..."},
               {"op": "delete", "path": "obsolete" } ] }

// Servidor, si base_version == hash_d actual del doc (acepta)
200 { "ok": true, "doc": { "...": "...", "version": "<hash_d_after>" } }

// Servidor, si difiere (rebasa)
409 { "ok": false, "error": "Conflicto. Recarga sobre la versión vigente.",
      "doc": { "id": ..., "model_name": ..., "path": ..., "version": "<hash_d actual>",
               "payload": { ... }, "semantic_tags": [...] } }
```

Reglas propuestas:

- El cliente **nunca mergea solo**: ante 409 muestra el payload vigente (va en el cuerpo del
  409) y la UI decide rebasar manualmente (o re-aplicar sus cambios encima y reintentar con la
  nueva `base_version`).
- `changes` se resuelve contra el payload **base del cliente** (no contra el del servidor):
  evita dependencia de orden de llegada; el servidor valida el resultado final con el modelo.
- Tolerancia de reloj nula (no hay timestamps): el `base_version` ES el token de orden.
- Modo legacy `{doc, payload}` sin `base_version` se mantiene (equivalente a `changes=[]`
  con `expected=payload` actual).
- `hash_c` no se usa para el conflicto; queda para detectar ediciones *fuera de banda* del
  `.md` (cambio de hash_c sin cambio de hash_d) en un futuro aviso, no bloqueo.

Trabajo pendiente detectado (fuera de alcance): decidir con el dueño de `document_routes.py`
si el envelope de `/document` debe emitir `version` para que un solo endpoint alimente al
cliente; y que `/save` devuelva la versión resultante (la vuelta siguiente lo necesita).

## 5. Validación real

- `python3 -m pytest tests/test_serve.py -q` → **25 passed**.
- `python3 -m pytest tests/ -q` → **4 failed, 952 passed**; los 4 fallos son **pre-existentes**
  a esta ronda (idénticos a la baseline anterior): `selfdoc/test_preflight.py::test_invalid_existing_document_prevents_any_sync`,
  `test_clean_code_rules[sldb/selfdoc/python_relation_registry.py]`,
  `test_clean_code_rules[sldb/cli/commands/selfdoc.py]`, `test_cli_v2::test_find_supports_physical_and_semantic`.
- Clean-code gate sobre los archivos tocados: OK.
- curl real contra `AgentsKBs/knowledge_psp` (servidor propio en `:8311`, código nuevo;
  el de `:8310` corre un snapshot anterior):
  - `GET /graph` → 168 documentos, cada uno con `version` (ej.
    `atom-antonia-aplicacion -> 272e83a3…c1258ac`).
  - `GET /document?id=atom-antonia-bienvenida` → envelope `{id, model_name, path, payload, semantic_tags, ir}`
    **sin** `version` (ruta de otro agente, ver §3).
## Merge de .sldb

Dos ramas que tocaron documentos distintos chocan igual en los índices derivados que siguen
versionados en `.sldb/`: `.sldb/core/store_index.yaml` (`store_hash`) y
`.sldb/core/models/<Modelo>.yaml` (`roster_hash`, `model_hash`, `documents_count`), y en las
listas `include` de `.sldb/store.yaml`. Los shards de `.sldb/core/documents/<Modelo>/` se
mezclan limpios (un archivo por documento) y `.sldb_cache/` no se versiona. Tres comandos:

- `sldb stores merge-driver --install`: una vez por clon. Escribe en `.gitattributes` las
  líneas `merge=sldb` de `.sldb/core/store_index.yaml`, `.sldb/core/models/*.yaml` y
  `.sldb/store.yaml`, y en `.git/config` `merge.sldb.driver = sldb stores merge-driver %O %A %B %P`
  y `merge.sldb.name`. Es idempotente. Git ejecuta el `sldb` del `PATH`: tiene que ser una
  versión que conozca `stores merge-driver`.
- `sldb stores merge-driver %O %A %B %P`: lo llama git, no se corre a mano. Un índice derivado
  conserva la versión de la rama actual (el `store_index.yaml` suma además los modelos, links y
  predicados que solo registró la otra rama); `.sldb/store.yaml` une los `include` de las dos
  ramas por modelo sin repetir rutas (y los links, modelos y predicados por nombre); cualquier
  otro archivo sale con 1 y queda como conflicto normal.
- `sldb stores rebuild-index`: después de cada merge o rebase que tocó `.sldb/`. Recalcula
  todos los hashes de los dos niveles desde los shards de `.sldb/core/documents/` y el contrato
  de cada modelo (roster, contrato, nodo del modelo, `store_hash`) y cuenta de nuevo los
  documentos. Si git dejó marcadores `<<<<<<<` en esos índices o en `.sldb/store.yaml` (un merge
  sin el driver), los repara uniendo los dos lados; un índice que no parsea y no tiene
  marcadores se toma de `HEAD`.

Procedimiento: `sldb stores merge-driver --install` (una vez), `git merge <rama>`,
`sldb stores rebuild-index`, `sldb stores check`, `git add .sldb && git commit`. Sin el driver,
cualquier comando que lea un índice con marcadores falla con
`<ruta> is a derived index that git could not merge: run `sldb stores rebuild-index` (and `sldb stores merge-driver --install` once per clone)`;
se corre ese comando y se sigue igual. Un conflicto en un shard de documento (las dos ramas
cambiaron el mismo documento) es real: se resuelve el Markdown y se corre `sldb stores update`.

Un store por repositorio: `sldb stores init` avisa (`alert: branch '<rama>' already has a store
at .sldb/`) cuando otra rama local ya tiene uno; en ese caso se mergea esa rama en vez de crear
un segundo store.
