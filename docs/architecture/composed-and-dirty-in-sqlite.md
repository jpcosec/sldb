# El compuesto se compone en memoria; los dirty viven en el índice SQLite

Estado: implementado. Ya no se escribe ningún derivado suelto en `.sldb_cache/` para el
índice de aristas compuesto ni para los conjuntos de documentos sucios: nada en
`composed/*.json`, nada en `documents_dirty.json`.

## Medición (corpus sintético grande, proceso nuevo por medición)

Cadena de `TaskDoc` (`depends_on` al anterior, título de ~200 caracteres), creado con la API
y medido en procesos separados: (a) `compose_edge_index` de un proceso de un solo uso, que en
el régimen anterior leía/escribía el JSON compuesto; (b) `compose_from_scratch`, que compone
desde las filas del índice sin tocar disco.

| documentos | JSON compuesto en disco | leer el JSON (a, en caliente) | componer desde shards (b) | RSS máx (a / b) |
|-----------:|--------------------------:|------------------------------:|--------------------------:|----------------:|
| 200        | 1,1 MB                    | 0,026–0,057 s                 | 0,047–0,062 s             | 46–53 / 48 MB   |
| 800 (4N)   | 4,2 MB                    | 0,068–0,075 s                 | 0,139–0,141 s             | 59–60 / 68 MB   |

La primera corrida de (a) además escribía el JSON (0,24 s con 800). Componer cuesta ~2× leer
el JSON en este rango, pero leer el JSON ya materializa el índice entero dos veces: primero
el árbol `dict` completo del archivo y después el `EdgeIndex` validado sobre él (en un store
grande ese árbol es varias veces el tamaño del archivo en memoria). Componer construye el
`EdgeIndex` una sola vez, desde filas que ya están en SQLite.

## Decisión: componer al vuelo, no guardar el compuesto

Las contribuciones por documento ya viven en el índice SQLite (`records` de tipo `edges`,
`edges_model`, `edges_store`): son el compuesto en piezas. `LayerRows` lista sus revisiones
sin leer los datos y solo parsea las filas cuya `rev` se movió; en un proceso vivo la
composición mantenida (`layered_compose`) re-lee solo eso, y en uno nuevo compone desde esas
filas. Guardar además el compuesto entero en la tabla `derived` no aportaría la lectura por
documento que se buscaba — los consumidores del índice lo necesitan entero — y reintroduciría
cargar un blob completo por proceso. Por eso no hay tabla ni archivo nuevo para el compuesto:
se compone en memoria y se descarta al salir el proceso.

La garantía comprobable es el test con N y 4N
(`test/components/sldb/store/test_composed_no_disk.py`): tras mover un documento, recomponer
re-lee como mucho las filas del store, del modelo y del documento movido (≤5 lecturas de
shard), igual con 30 que con 120 documentos, y ningún `composed/*.json` aparece. Un build
sigue barriendo los `composed/*.json` que un sldb anterior haya dejado
(`store/disk_caches.py`).

## `documents_dirty` se mudó al índice

Los conjuntos sucios por namespace (`documents_dirty`) se guardan en dos tablas del índice
del propio store — `dirty_documents` (model, namespace, name) y `dirty_namespaces` (los
namespaces con baseline aunque estén vacíos) — sellados en `meta.dirty_signature` con la
misma identidad+generation del índice, como hacía el archivo firmado. Guardarlos no mueve la
generation (ningún `next_rev`): el sello queda fijado al guardar y la próxima escritura del
índice lo invalida, que es exactamente la semántica del JSON anterior. Un sello ausente,
distinto o corrupto lee como «sin baseline» (se comparan todos los documentos) y borra las
filas. El rollback de una transacción fotografa y restaura las filas
(`documents_dirty_persist.snapshot`/`restore`) en vez de los bytes de un archivo.

## Los locks se quedan en `.sldb_cache/locks/`

El lock del store (`locks/store.lock`) sigue siendo un archivo porque su mecanismo es
`flock` entre procesos: necesita un archivo estable (mismo inode) que disputar, y coordina
escrituras que no son filas SQLite (los archivos que una transacción toca fuera del índice).
Meterlo «en SQLite» no lo mueve de sitio lógico: el propio SQLite ya bloquea su archivo con
su mecanismo, pero eso no cubre el resto de la escritura ni a un proceso que todavía no abrió
el índice. El archivo de lock no guarda datos (se abre vacío y se cierra), así que dejarlo en
la caché es la opción correcta y no un derivado suelto más.
