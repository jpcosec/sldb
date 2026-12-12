# Qué del store se versiona y qué se regenera

Estado (2026-12-07): implementado. Decisión del dueño (2026-12-07): los Markdown y
`.sldb/store.yaml` son la verdad; el índice es derivado, vive en SQLite
(`.sldb/core/index.sqlite`), se reconstruye de ellos y no se versiona. Reemplaza la frontera del
2026-11-04, que versionaba `.sldb/core/` en YAML para leer de git el pasado del árbol: cada
escritura reescribía 4 a 7 archivos de `core/`, las sesiones en paralelo chocaban en ellos al
integrar y un `.md` editado a mano dejaba el índice atrasado hasta `deskops desk update
--apply`. El pasado de un documento se sigue leyendo de git, sobre el `.md` mismo (`sldb docs
history`, `src/sldb/api/documents/document_history.py`).

## 1. El layout

```
<raíz>/
  .gitignore                 contiene `.sldb_cache/` y `.sldb/core/`
  .sldb/
    store.yaml               versionado: la declaración (modelos, links, predicados, generadores, include, policy)
    core/index.sqlite        ignorado: el índice derivado (más -wal y -shm de SQLite)
  .sldb_cache/               ignorado: otras cachés (grafos, corpus, índices compuestos, lock)
```

Tablas de `index.sqlite` (`src/sldb/store/io/index_schema.py`):

- `documents`: una fila por documento trackeado (`DocumentEntry`: source_hash, content_hash,
  field_hashes...), con el mtime y el tamaño del archivo cuando se hasheó y su raíz Merkle;
- `sections_hash`: el hash de cada sección de cada documento, en orden (`section_merkle.py`):
  la raíz del documento es el hash de su cabecera y de esa lista, así que una sección cambiada
  mueve su hash y la raíz, no los de sus hermanas;
- `records`: el resto, por tipo: `store_index` (raíz del árbol y registro de modelos),
  `models` (nodo de cada modelo), `sections`, `semantic`, `edges`, `edges_model`, `edges_store`,
  `semantic_dag`;
- `meta`: versión del esquema, `built:<store>`, `identity` (nueva en cada reconstrucción) y
  `generation`, que mueve cada escritura.

El resto de `sldb.store.io` sigue nombrando cada registro por la ruta YAML que tenía
(`core/documents/<Model>/<doc>.yaml`, `.sldb_cache/sections/<Model>/<doc>.yaml`...):
`index_key.key_of` la convierte en la clave de la fila. Esas rutas ya no son archivos. Una
escritura es una transacción SQLite: `store_lock` abre `BEGIN IMMEDIATE` en el bloque más
externo y un error deshace todas las filas que escribió.

## 2. Qué es fuente y qué se deriva

**Fuente (versionada):** los Markdown, el código y los modelos Python, y `.sldb/store.yaml`.
`stores init` escribe un `store.yaml` vacío y `declaration_sync`/`declaration_links` lo
mantienen al día cuando se registra un modelo, se trackea o destrackea un documento, se enlaza
un store o cambia un predicado.

**Índice (`.sldb/core/index.sqlite`, ignorado):** el primer `open_store` de un store sin índice
lo construye desde `store.yaml` y los Markdown (`api/stores/index_build.py`). Un store sin
`store.yaml` pero con el `core/` YAML de antes toma de ahí solo el registro de modelos y los
nombres y rutas de sus documentos; ningún hash de esos YAML se lee: todo se rehashea del `.md`.
Cada lectura (`open_store`) hace `lstat` de cada documento trackeado y relee solo los que
cambiaron de mtime o tamaño; si el texto cambió, los reindexa (`stale_refresh.py`), salvo que
la policy declarada del store diga `error` o `hook:` para `data-mutation` o el documento sea
`source_raw`: esos quedan para `stores check`. `stores check` tampoco abre un documento cuyo
archivo tiene el estado que el índice registró.

`knowledge/symbols/` sigue siendo derivado (lo escribe `selfdoc python-sync`) y la declaración
lo lista en `derived`, con `.sldb/core/` y `.sldb_cache/` que siempre lo son para la copia de
`stores build --check`.

**Revisión de la decisión de versionar `.sldb/core/`.** La frontera del 2026-11-04 versionaba
el YAML de `core/` para leer de git el pasado del árbol; la decisión del 2026-12-07 la
reemplaza: el pasado se sigue leyendo de git, pero sobre los Markdown mismos (`docs history`),
no sobre el índice, y `.sldb/core/index.sqlite` no se versiona. Los hashes que el índice
persiste no son el registro histórico: son la invalidación del presente —diagnósticos,
cachés, guardas de concurrencia, anclas y claves del índice de aristas— y por eso viven en
filas derivadas que se reconstruyen, no en archivos versionados que cada escritura reescriba
y que las sesiones en paralelo disputen al integrar. El propósito y los consumidores de cada
hash (`source_hash`, `content_hash`, `field_hashes`, `roster_hash`, `contract_hash`,
`model_hash`, `store_hash`, los hashes de sección y su `root_hash`) se enuncian una sola vez,
en su átomo —empieza en `docs/atoms/source-hash.atom.md` y sigue en los demás
`docs/atoms/*hash*.atom.md`—; la tabla del README se genera desde esos átomos y ningún otro
documento vigente redefine esos propósitos ni usa los nombres de una letra anteriores, que
solo quedan como alias de lectura y en el contrato v1 de la exportación semántica.

## 3. Los comandos

- `sldb stores init` crea `.sldb/` con un `store.yaml` vacío y agrega las líneas `.sldb_cache/` y
  `.sldb/core/` al `.gitignore` de la raíz si ninguna línea ya las nombra (idempotente); nunca
  borra ni reordena otra línea.
- `sldb stores build` lee `.sldb/store.yaml`, registra modelos y links, corre los generadores,
  trackea cada `include` y reconstruye los índices y la caché. Es idempotente. En un clon limpio
  (que trae `.sldb/` entero), `stores build` seguido de `stores check` da PASS. `stores build
  --check` construye una copia de los fuentes sin `.sldb/core/`, `.sldb_cache/` ni lo declarado
  en `derived`, y falla si esa copia no pasa `stores check`, si algo trackeado no está declarado
  o si trackea distinto que el store local.
- `sldb stores check` emite dos hallazgos sobre el `.gitignore` (`src/sldb/core/finding.py`),
  evaluados con `git check-ignore --no-index` desde la raíz del repo:
  - error `stores/declaration_ignored` (exit 1) si git ignora `.sldb/store.yaml`;
  - alert `stores/core_not_ignored` (exit 0) si `.sldb/core/` no está ignorado;
  - alert `stores/cache_not_ignored` (exit 0) si `.sldb_cache/` no está ignorada.
- `sldb stores rebuild-index` reconstruye el índice entero desde las fuentes (antes repara
  marcadores de conflicto en `store.yaml`). `deskops desk update --apply` sigue funcionando.
  Fuera de un work tree de git no hay policy y no hay hallazgos.
- `sldb stores migrate-layout [--store PATH] [--force]` lleva un store del layout anterior al
  actual: mueve el contenido de `.sldb/runtime/` a `.sldb_cache/` (edges, sections, semantic,
  graphs, locks), se niega si `.sldb_cache/` existe con contenido salvo `--force` (que la borra
  primero), borra `.sldb/runtime/journal/` sin archivarlo, elimina `.sldb/runtime/` y reescribe
  el `.gitignore` de la raíz: quita solo las líneas cuyo patrón, sin barras inicial ni final,
  es `.sldb/core` o `.sldb/runtime`, pone `.sldb_cache/` donde estaba la primera de ellas (al
  final si no había ninguna) y conserva las demás líneas y comentarios tal cual. Sin
  `.sldb/runtime/` no hay nada que mover y solo corrige el `.gitignore`, así que correrlo dos
  veces es inocuo. Sin `--store` descubre el store como los demás comandos `stores`.

## 4. Adoptar el índice SQLite en un repo que versionaba `.sldb/core/`

1. `git rm -r --cached .sldb/core` y la línea `.sldb/core/` en el `.gitignore` de la raíz.
2. Si el store no tiene `store.yaml`, `sldb stores declare` lo escribe desde el índice actual
   antes de dejar de versionar `core/` (sin él, un clon limpio no tiene de dónde reconstruir).
3. El siguiente `open_store` construye `index.sqlite`; `sldb stores check` debe dar PASS.

## 5. Lo que sigue bloqueando un clon limpio

- 15 modelos (48 documentos del desk) se heredan del store de deskops por el link
  `../deskops/.sldb`. Un clon solo de sldb no los resuelve: el CI necesita deskops al lado,
  con la misma ruta relativa.
- 3 modelos de pron (AnchorDoc, ProjectionDoc, MoveDoc, con documentos en `ledger/`) viven en
  el store de pron y sldb los hereda por `../pron/.sldb` (106ed3c0). pron no versiona su
  `.sldb/` y lo construye con su propio CLI (`make world`); el CI de sldb corre `make world`
  en el checkout hermano de pron antes de reconstruir el de sldb. Un generador de `store.yaml`
  solo corre subcomandos de sldb, a propósito.
