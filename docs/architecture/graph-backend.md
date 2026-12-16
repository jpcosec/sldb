# GraphBackend: the seam under every graph analysis

Estado (2026-11-05): contrato del nodo GO03 del plan
`desk/drawer/plans/grafo-operable` (gate G_SEAM). Fija la costura `GraphBackend` sobre
networkx. Cualquier motor futuro —Kùzu, Neo4j, Datalevin— entra detrás de esta costura; las
reglas y los comandos no lo ven. La semántica de los predicados vive en
[`rules-language.md`](rules-language.md); la proyección llegó en GO04 y el evaluador
completo en GO05.

## El protocolo

`components/sldb/store/graph/backend/protocol.py` declara tres operaciones:

```python
load(index, projection) -> None
eval(predicate, subject=None) -> list[finding]
analyze(op, **args) -> resultado
```

- **`load`** guarda en la instancia el índice compuesto y la proyección. El índice es el
  objeto que devuelve `sldb.store.edge_index.compose.compose_edge_index`: nodos y aristas ya
  resueltos. **Compose queda fuera del backend**: él lo produce y se lo entrega a `load`.
  Devuelve `None`.
- **`eval`** evalúa un predicado sobre un sujeto. El sujeto es un payload (`dict`) o un
  `export_id` (`str`). Si es un `export_id`, se lee la proyección cargada; sin proyección o
  sin ese id, `eval` levanta `ValueError("sin proyección para <id>")`. Sin sujeto, evalúa
  el dominio entero (sección «eval» más abajo).
- **`analyze`** responde una pregunta de grafo completo con los argumentos que las
  operaciones ya reciben. Hoy son las diez de `sldb.edges.graph.analyze`: `path`, `paths`,
  `cycles`, `order`, `layers`, `components`, `islands`, `isolated`, `central` y `similar`;
  las seis de la CLI (`path`, `cycles`, `order`, `components`, `central`, `similar`) son el
  subconjunto que el contrato del nodo nombra.

El backend **nunca expone su grafo interno**. Se guarda en un atributo privado y las
operaciones lo usan dentro; no hay accesor público ni fuga del `MultiDiGraph` de networkx.

La implementación actual, `NetworkXBackend`, envuelve `sldb.store.graph.analysis` sin
cambiar ninguna respuesta.

## eval (GO03, completo desde GO05)

Evalúa el lenguaje entero de [`rules-language.md`](rules-language.md): booleanos, caminos
(`campo`, `rel:<tipo>`, `^`, clausura `+`), cuantificadores `any`/`all`/`none`, `count`,
sustitución `{campo}` desde el sujeto. El predicado llega
como texto (se parsea, `WherePredicateError` si no parsea) o ya parseado (`Predicate`, de
`sldb.store.graph.language`).

`NetworkXBackend` arma sobre el índice cargado la vista mínima del lenguaje
(`backend/index_view.py`): los documentos por `export_id`, su payload (la proyección de
`load`, o la que el shard lleva), su familia (`base_models` de los nodos de modelo,
transitivamente) y las aristas del índice (`field` y `declared` de `metadata`; las aristas hacia
nodos que no existen se descartan). El mismo evaluador corre sobre el grafo de los tests
(`eval_predicate`) y da los mismos findings.

- **Con sujeto** (payload o `export_id`): un finding. Un `export_id` sin proyección cargada
  sigue siendo `ValueError("sin proyección para <id>")`.
- **Sin sujeto:** un finding por documento del dominio (`rules-language.md` §6): los de la
  proyección cargada, o todos los nodos de documento del índice si `load` recibió `None`.
- Al atravesar un campo `F` del origen cuyo payload trae `F__anchor_state`, cada elemento
  alcanzado expone esa entrada como `anchor_state` (lista: el elemento `i`; escalar: el valor).
  Al atravesar `^F`, la entrada se lee del elemento alcanzado, que es el que tiene el campo `F`
  (GO07: `any(^subject: anchor_state = "intact")` desde el sujeto de una Review).

Cada resultado es un finding de la forma fijada en `rules-language.md` §4 y §6:

```json
{"node": "Task:a", "holds": "true", "clause": "status = \"open\"", "seen": {"status": "open"}}
```

## Selección por store.yaml

`.sldb/store.yaml` puede declarar:

```yaml
graph_backend: networkx
```

- **Ausente**: se usa `networkx` (también si el store no tiene declaración).
- **`"networkx"`**: aceptado.
- **`"oxigraph"`**: aceptado (`OxigraphBackend`, requiere el extra `rdf` / `pyoxigraph` para la
  proyección RDF y SPARQL 1.1; delega `analyze` en `networkx`).
- **Cualquier otro valor**: el store falla al cargar la declaración con el mensaje exacto
  `graph_backend <valor> no admitido; admitidos: ["networkx", "oxigraph"]`.

La resolución vive en `components/sldb/stores/declared_store.py` (`backend_for`, que llama a
`declared_graph_backend` en `components/sldb/stores/store_declaration.py` y pasa el nombre a
`make_backend` en `components/sldb/store/graph/backend/__init__.py`). Así el paquete `store` no
importa nada de `sldb.api`. `sldb graph sparql` y `sldb graph export-rdf` (API:
`graph_sparql` y `graph_export_rdf` en `sldb.edges.graph.sparql`, reexportadas en `sldb.api`)
proyectan el índice de aristas a RDF y ejecutan SPARQL 1.1 de solo lectura sobre esa proyección.

Para tests y para futuros motores, un llamador de Python puede inyectar una instancia:
`graph_path(..., backend=motor)`, `GraphAnalysisCLI(backend=motor)` o
`GraphCLI(backend=motor)`. `store.yaml` sigue siendo el selector de producción.

## Regla de la costura

Toda capacidad de análisis de grafo entra por `analyze`; toda evaluación de predicados entra
por `eval`; toda lectura de un índice entra por `load`. Un motor nuevo implementa las tres
operaciones y nada más cambia: ni las reglas, ni la API, ni la CLI conocen networkx.

## La proyección del payload (GO04)

Estado (2026-11-06): contrato del nodo GO04. `load` lee el índice de aristas; desde la
versión 5 (`EDGE_INDEX_VERSION`) cada nodo de documento lleva, persistidos en su shard,
cuatro campos de primer nivel de `EdgeNodeRecord` (no van en `facets`, que sigue siendo solo
de lectura). Los demás nodos (secciones, modelos, campos, tags...) los dejan vacíos y el
shard no los escribe.

- `payload`: mapa plano campo → valor con los campos de nivel superior del payload extraído
  cuyo valor es escalar (str, int, float, bool) o lista de escalares (incluida la vacía). Si
  el modelo declara `__indexed__`, exactamente esos nombres; un nombre ausente en el payload
  de un documento se omite.
- `field_hashes`: el mapa completo de `DocumentEntry.field_hashes` (todos los campos, no solo
  los proyectados).
- `source_hash`: el `hash_c` de la `DocumentEntry`.
- `contract_signature`: sha256 del JSON canónico (claves ordenadas, UTF-8, sin espacios) de
  `{fields, references, containment, compositions}`: todos los nombres de campo del modelo
  tras la herencia y los nombres de `__references__`, `__containment__` y `__compositions__`,
  ordenados; un atributo ausente aporta la lista vacía. Solo nombres.

### Omisiones

- Un campo cuyo valor es un diccionario (un bloque `dict`, un submodelo) o una lista con algún
  elemento no escalar (una tabla) no se proyecta: se lee con `--where` o con el documento.
- Un campo nulo no se proyecta: la extracción lo descarta (`exclude_none`), así que en la
  proyección está ausente, igual que un campo que el documento no tiene.
- Los valores son los del payload en modo JSON: una fecha o un enum llegan como cadena.
- Un modelo que no se puede cargar al reconstruir deja `payload` vacío y `contract_signature`
  en `""`; abrir el store no falla.
- Las relaciones, los tipos de relación y las anclas no son nodos de documento: no llevan
  proyección.
- `__indexed__` se valida al cargar el modelo (`resolve_model_ref`): un nombre que no es campo
  del modelo tras la herencia, o cuyo tipo declarado no es escalar ni lista de escalares, es
  `SLDBModelError` con el modelo y el campo. Cuentan como escalares los tipos cuya forma JSON
  es escalar (enums, fechas, UUID, `Literal` de escalares).
- `__indexed__` no entra en `contract_signature` (el contrato fija sus cuatro claves): cambiarlo
  en un modelo con documentos ya indexados reproyecta un documento cuando se reconstruye su
  shard (su texto cambia o la reconstrucción es completa), no antes.

### Staleness

`EdgeIndex.stale` nombra un documento cuando su shard falta, se construyó desde otro hash o
bajo otra `EDGE_INDEX_VERSION` (un shard de versión 4 queda stale al abrir y entra al dirty
set; la siguiente escritura o `stores build` lo reconstruye), cuando el texto del archivo ya
no da el `source_hash` del shard (edición fuera de sldb) o cuando la firma del modelo cargado
difiere de la guardada (por ejemplo, un campo nuevo en `__references__`). Las dos últimas se
comprueban en cada lectura del índice (`compose_edge_index` con `model_type_of`, que pasan
`load_edge_index` y `rebuild_edges`), no se guardan con el índice compuesto: ninguna mueve un
shard. El hash de cada archivo se recuerda mientras su mtime y su tamaño no cambien.

Leer el índice abre lo mínimo (SEGURIDAD, nota 9c9dac6b; `unreadable_reason`, `source_stat` y `read_source_text` en `sldb/store/source_read.py`):

- Una ruta trackeada que resuelve fuera de la raíz del proyecto (`project_root(store_path)`:
  un symlink, o un directorio del camino, que escapa) no se abre ni se hashea: el documento
  sale en `stale` y `stores check` lo nombra con la alerta `store/path-outside-root`.
- Una ruta trackeada que es un symlink, aunque apunte dentro de la raíz, tampoco se sigue:
  `stale` y la alerta `store/symlink-not-read`. Los archivos se abren con `O_NOFOLLOW`.
- Cada shard de documento guarda `source_stat` (`[mtime_ns, size]` del `lstat` del archivo
  cuyo texto da su `source_hash`, tomado al construirlo y solo si el texto coincide). Un
  archivo cuyo `lstat` sigue siendo ese no se abre: un proceso nuevo sobre un store recién
  construido no abre ningún `.md` del proyecto. Solo se lee un archivo cuyo stat cambió.
- `stale` sigue siendo `list[str]`; el motivo está en el hallazgo de `stores check`.
- Un shard sin `source_stat` (construido antes) se hashea como antes. La primera
  reconstrucción de aristas tras actualizar recorre una vez los documentos de cada modelo y
  completa el stat de los shards que reutiliza, sin cambiar la versión ni el contrato de
  ningún shard. Un archivo tocado sin cambiar su texto (stat nuevo, mismo hash) se lee una vez
  por proceso hasta que su shard se reconstruya.
- La guarda es el único punto de apertura de un documento trackeado en todo el store
  (SEGURIDAD resto, tarea secrest): `guarded_text(root, path)` lee el texto o da `None` (falta,
  o no se lee), y `refuse_unreadable(root, path)` levanta `SLDBStoreError` antes de abrir.
  La reconstrucción (`rebuild_edges`, secciones, tags semánticos), la extracción en tiempo de
  ejecución (`load_runtime_documents`), el rehash de `stores update` y `stores build`, y los
  escaneos de `stores check` (ruido estructural, pérdida al reescribir) pasan por ella: un
  documento que no se lee no entra a esos índices; `stores update` y `stores build` lo nombran
  con su hallazgo (`[warning] alert: [store/path-outside-root] Modelo:nombre: ...`; en
  `skipped_documents` como `nombre (store/path-outside-root)`, y `build_store` lo reporta en la
  clave `unread`) y siguen con los demás. `stores build` no trackea un path declarado que es
  symlink o escapa de la raíz, y `stores build --check` copia los symlinks como symlinks a la
  copia de trabajo, donde la misma guarda los nombra (alertas `copy: <path>`).
- `docs track` de un path que es symlink o resuelve fuera de la raíz se rechaza antes de abrirlo
  (antes se resolvía el path y se trackeaba el destino). `docs update` / `save_document_payload`
  / `replace_text` sobre un documento así se rechazan antes de leerlo o escribir a través de él.
- Fuera del store (SEGURIDAD resto 2, tarea secrest2), cada superficie actúa sobre el veredicto de
  la guarda por `sldb/store/source_guard.py`, con los códigos de `stores check`:
  - **Objetivo único** (`sections show|fields`, `ast show docs/<doc>`, `docs compose <doc>`,
    `GET /document/ir`, `/sections`, segments, `run_view`, `selfdoc` en `knowledge/`):
    `target_text` / `refuse_unread` levantan `SLDBDocumentTargetError('[store/path-outside-root]
    Modelo:nombre: ...')`, exit 1. `runtime_document` da ese error, no `Unknown document target`,
    cuando el nombre pedido es un documento que la guarda no deja leer.
  - **Agregadas** (`edges rebuild|rewrite|init`, grafo de proyecto, `find`, registros de campos,
    `list_views`, `models update`, backfill): `aggregate_text` emite el hallazgo como warning y
    sigue sin ese documento.
  - **Enlaces**: el resolver chequea la guarda **antes** de resolver (antes `.resolve()` perdía el
    symlink y entregaba la ruta de afuera). Un `[[x]]` / `![[x]]` cuyo destino no se deja leer
    queda como estaba escrito, sin abrirlo ni emitir su ruta.
  - **Escrituras**: `write_source_text` / `write_source_bytes` abren con `O_NOFOLLOW` (docs
    update, `replace_text` por `transaction.write_file`, `create_document`, backfill, `edges
    init`); un symlink puesto tras el chequeo (TOCTOU) falla como `store/symlink-not-read` sin
    escribir. `stamped_file` lee con `O_NOFOLLOW` y nombra el symlink en lugar de un ELOOP.
  - `stores update` lista un documento no leído bajo `Skipped unread documents: b
    (store/path-outside-root)`, no como faltante.
  - `models/` (capa 0) no importa el store: `StructuredNLDoc` repite inline la guarda al leer un
    documento compuesto (symlink o fuera de `ref_root`: no se lee).

### Consulta

`StructuredQuery` filtra sobre la proyección con
`FacetFilter(facet="payload", where='status = "open"')`: un predicado del lenguaje de
`rules-language.md` sobre los campos de la facet, sin caminos (un camino es
`SLDBGraphArgumentError`). Se evalúa sobre lo que dice el shard: nunca se re-extrae un
documento. Lo evalúa el mismo evaluador que `--where`; por eso `"x" in f` sobre una cadena es
subcadena y `has(f)` / `not has(f)` tratan `""` como ausente. Solo los nodos de documento
tienen la facet; los demás no casan con un filtro `payload`. Sobre un campo ausente (nulo) solo
decide la presencia (`not has(f)` true, `has(f)` false; ninguna comparación, `in` ni `~` se
cumple); sobre una lista, `"x" in f` es pertenencia, `f = v` / `f != v` comparan la lista
entera, `f > v` / `f < v` / `f ~ "^x"` dan false, `not has(f)` false y `has(f)` true. `=` /
`!=` usan la igualdad de Python sin coerción (`1 == 1.0`, `True == 1`); una comparación que
Python no puede ordenar da false. Un filtro que nombra un campo
que ningún modelo proyecta (diccionario, lista no escalar, fuera de `__indexed__`, o inexistente)
es `SLDBGraphArgumentError` con el nombre del campo; un campo proyectable ausente en todos los
payloads da el conjunto vacío. La lista de campos proyectables por modelo vive en el shard del
modelo (`ModelEdges.projected_fields`) y el índice compuesto la expone en
`EdgeIndex.payload_fields`. Las facets existentes (`identity`, `semantics`, `source`...) no
cambian, y `GraphNode` no gana claves.
