# Catálogo de operaciones primitivas: propuesta para JP

Estado: **decidida el 2026-12-14** por Claude con delegación explícita de JP ("dale, confío en tu criterio"): se adopta la recomendación de cada punto de §9. Sin implementar; destraba la CLI por la taxonomía y E2 de deskops.

Bases verificadas: sldb `origin/main@288413160`; kimun en solo lectura, `~/proyectos/kimun`
`@e77f39a1`. El diseño del modelo semántico está aprobado por JP el 2026-12-14
([`semantic-model-design.md`](semantic-model-design.md)); sus decisiones (ontología primero,
forma SHACL como lenguaje único con dos clases de forma, SPARQL portable y Datalog interno,
PROV-O y Web Annotation para procedencia y anclas) son la base de los sustantivos de §2.

Método: [`../spec/mecanismos/metodologia-rediseno-de-comandos.md`](../spec/mecanismos/metodologia-rediseno-de-comandos.md)
(aprobada por JP el 2026-11-30), pasos 1 a 9. Este documento sigue ese orden y dice, en cada
paso, qué se hizo y qué queda pendiente. La tarea que lo encarga es
`desk/tasks/task-redisenar-los-comandos-de-sldb-aplicando-la-metodologia-primitivas-con-payload-json-code-mode-y-oper.md`.

## 0. Vigencia: las condiciones de «Cuándo se aplica» se cumplen

La metodología exige cuatro condiciones antes de aplicar los pasos. Verificadas contra
`origin/main@288413160`:

| Condición | Estado |
|---|---|
| Diseño del modelo semántico hecho y comparado con kimun | **Cumplido**: aprobado por JP el 2026-12-14 (`semantic-model-design.md`, cabecera) |
| `contracts/modulos_por_revisar.toml` vacío | **Cumplido**: sin entradas `[[...]]`; su cabecera registra la revisión del 2026-11-30 |
| Test de uso completo de la CLI | **Cumplido**: `test/bases/sldb/cli/test_cli_full_use.py` existe |
| Catálogo de operaciones de kimun publicado (`kimun.ops`) | **Cumplido como código**: `kimun/src/kimun/ops/sdk.cljc` declara `sdk-catalog-entries` (67 entradas con `:name`, `:signature`, `:read-only`) y `kimun/src/kimun/ops/envelope.cljc` fija el sobre de salida. No es un documento aparte: el catálogo *es* ese código |

Borrador previo: no existe un catálogo de primitivas anterior. Lo que hay es
[`command-taxonomy.md`](command-taxonomy.md) (2026-11-27), que es el **inventario** de las
cuatro caras con sus marcas —el insumo del paso 2, no el resultado—, comprobado por
`test/project/test_command_taxonomy.py`. Y el registro de ejes y anillos en
`desk/drawer/plans/ejes-y-anillos-de-operaciones/README.md`, que ya fijó: todo tipo de nodo y
de arista admite crear, leer, cambiar y borrar; hay operaciones sobre el store entero; y la
navegación es una sola. Este catálogo no reescribe ninguno de los dos: los consume.

El número de partida (medido hoy con los ayudantes de `test/project/test_command_taxonomy.py` y
`sldb --help`): **238 nombres en `sldb.api.__all__`** (`components/sldb/api/__init__.py`), **140
comandos hoja de CLI**, **62 menciones de rutas en `serve`** (59 rutas distintas) y **16
herramientas MCP**: 138 filas de operación en la taxonomía. El resultado: **24 primitivas**
(§3). La CLI para personas no es el catálogo: es un cliente fino con pocos nombres (paso 9).

## 1. El sobre común de entrada y salida

Toda primitiva recibe **un solo objeto JSON** (sin flags por campo) y devuelve el sobre de
kimun (`kimun/src/kimun/ops/envelope.cljc`), que ya es el contrato de sus caras:

- éxito: `{"ok": true, "command": "<primitiva>", "store": {"name": ..., "path": ...},
  "revision": <hash o null>, "data": {...}, "warnings": [...]}`;
- fallo: `{"ok": false, "error": {"type": "<ns/nombre>", "message": "...", "data": {...}},
  "exit": <n>}`, con las clases de salida de kimun (`kimun/docs/v2/06-superficies-y-cli.md` §1):
  0 ok, 1 ausente, 2 ambiguo, 3 rechazado, 4 conflicto, 5 store, 6 uso, 7 capacidad,
  70 inesperado. sldb ya tiene los tipos que caen ahí (`ConflictError` → 4,
  `AmbiguousSelectionError` → 2, `SLDBValidationError` → 3, `SLDBStoreError` → 5, en
  `components/sldb/core/exceptions/`).

Entrada común: `{"store": "<ruta o nombre del store>", "actor": "<quién escribe>", ...}`.
Quién dijo algo nunca lo inventa la operación: viene en la entrada o se resuelve como en
`kimun.ops.author` (argumento, entorno, git, nombre de la cara).

**Salida con alcance (principio 8, `docs/spec/principios/fundamentos.md` §8):** toda lectura
devuelve en `data.scope` hasta dónde miró: `{"complete": bool, "scanned": n, "truncated":
bool, "stale": [ids]}`. «No hay» (`complete: true`, cero resultados) se distingue así de
«no se miró» (`complete: false`). Preguntar no escribe: si una lectura absorbe una edición
hecha fuera de la API, eso es una escritura que se declara en `warnings`, no un efecto oculto.

**Permiso y escritura (nivel 2 del spec):** los niveles ya existen en sldb
(`bases/sldb/mcp/mutability.py`: `READ=0`, `CONTENT=1`, `RULES=2`, fijados por el operador, no
por quien llama). Una primitiva que escribe declara su nivel; escribir un documento pasa por
**proponer** (`changes_propose`), **comprobar** (`validate` sobre el plan, con guardas
`expected_version`/`expected_hash`) y **aplicar** (`changes_apply`). Las primitivas de
escritura directa (`documents_write`, `facts_assert`) son atajos de ese camino para un solo
cambio y lo ejecutan entero por dentro: no lo saltan.

## 2. Paso 1: el catálogo derivado del spec, sin mirar las caras

Los sustantivos salen de `docs/spec/estructuras.md` y del modelo semántico aprobado, no de los
nombres de hoy. Para cada uno, qué verbos admite (crear, leer, cambiar, declarar retirado):

| Sustantivo (del spec) | Verbos que admite | Primitiva |
|---|---|---|
| Nodo y hecho (la proposición es el triple) | afirmar, retirar, leer | `facts_assert`, `facts_retract`, `nodes_read` |
| Relación (un hecho entre dos nodos; enlazar es crear) | afirmar, retirar, seguir | las mismas tres, y `navigate` para seguir |
| Consulta (una sola navegación, eje 4) | partir de una dirección, seguir relaciones, filtrar | `navigate`, `query_execute` |
| Documento (proyección de una clase a texto, semantic §5) | leer el payload, escribir el payload, corregir un campo, desatar, retirar | `documents_read`, `documents_write`, `documents_patch`, `documents_untrack`, `documents_delete` |
| Texto sin store (la proyección sola) | extraer, renderizar | `text_extract`, `text_render` |
| Ancla (el sensor hacia afuera) | atar una parte, resolver cómo está ahora | `anchors_attach`, `anchors_resolve` |
| Modelo y ontología (la forma de una clase) | declarar, leer, retirar; comprobar contra la forma | `models_declare`, `models_read`, `models_remove`, `validate` |
| Regla (un nodo más) y acción (transición) | comprobar; aplicar una transición declarada | `validate`, `transitions_apply` |
| Lote (proponer/comprobar/escribir) | planear sin escribir, aplicar, deshacer | `changes_propose`, `changes_apply`, `changes_undo` |
| Búsqueda por texto (no es el grafo: paso 6) | encontrar en archivos y corpus | `search_text` (Anillo 3, ver §5) |
| Proyección hacia afuera (exportar) | sacar el grafo en otro formato | `projection_export` |
| Store | levantar, poner al día lo derivado, revisar la salud, migrar | **no son primitivas**: lista de operación (§4) |

De esta tabla salen las 24 primitivas de §3, antes de clasificar el inventario. Que el paso 2
confirme o corrija esta tabla es la prueba de que no falta ni sobra nada.

## 3. Paso 3: las 24 primitivas, con su ficha

Una fila por primitiva. `Campo` es el contenido de `data` (o el cuerpo de la entrada, fuera del
sobre común de §1). Errores: se nombran los tipos propios además de las clases de salida.
El detalle de cada una —incluido su equivalente hoy en sldb y en kimun— está en los datos
declarados (`contracts/primitive_catalog.json`, clave `primitives`).

### Grafo (el kernel)

| Primitiva | Efecto | Entrada (JSON) | Salida (`data`) | Errores propios |
|---|---|---|---|---|
| `facts_assert` | escribe (1) | `{"facts":[{"r","a","b","how","by","at"?,"supports"?}]}` | `{"asserted":[ids]}` | `validation` (3): relación no declarada o extremos fuera de su forma; `conflict` (4) |
| `facts_retract` | escribe (1) | `{"facts":[ids]}` o `{"r","a","b"}` | `{"retracted":[ids]}` | `missing` (1). Retirar un hecho declarado u observado **no lo borra**: queda el hecho «ya no va» (P7) |
| `nodes_read` | lee | `{"nodes":[direcciones], "include":["facts","anchors"]}` | `{"nodes":[{id, facts, anchors}], "scope"}` | `ambiguous` (2) si una dirección pelada nombra a más de uno, con candidatos |
| `navigate` | lee | `{"from":dir, "follow":[relaciones], "depth":n, "where":<predicado>, "limit":n}` | `{"nodes":[...], "edges":[...], "scope"}` | `ambiguous` (2) en el origen; nunca vacío silencioso: `scope.complete` |
| `query_execute` | lee | `{"dialect":"sparql\|where\|datalog", "query":"...", "vars":{...}, "limit":n}` | `{"rows":[...], "scope"}` | `rejected` (3): consulta que escribe o fuera de la declaración |

### Documentos y texto

| Primitiva | Efecto | Entrada | Salida | Errores propios |
|---|---|---|---|---|
| `documents_read` | lee | `{"doc":dir, "format":"payload\|markdown\|ast", "parts":["fields"\|sección...]}` | payload JSON del documento (un solo formato por lectura), o el texto/Markdown pedido | `missing` (1); `ambiguous` (2) |
| `documents_write` | escribe (1) | `{"doc":dir, "payload":{...}, "expected_version":?, "expected_hash"?}` | `{"doc", "version"}` | `conflict` (4) si la guarda no calza, sin escribir nada; `RuleViolation` (3) con hallazgos `on_write` como dato |
| `documents_patch` | escribe (1) | `{"doc":dir, "set":{ruta:valor}, "remove":[ruta], "expected_version"?}` | `{"doc", "version", "changed":[rutas]}` | `field_type`/`field_path` (3) |
| `documents_untrack` | escribe (1) | `{"doc":dir}` | `{"doc", "detached":true}`: el archivo queda, el nodo pierde su ancla | `missing` (1) |
| `documents_delete` | escribe (1), externo si borra el archivo | `{"doc":dir, "remove_file":false, "confirm":true}` | `{"doc", "retired":true}` | `conflict` (4) sin `confirm`; el borrado de archivo es el efecto externo declarado, nunca por defecto |
| `text_extract` | lee | `{"model":<forma>, "text":"..."}` | payload JSON | `validation` (3) |
| `text_render` | lee | `{"model":<forma>, "payload":{...}}` | `{"text":"..."}` | `validation` (3) |

`documents_read` reemplaza a las seis lecturas de hoy (`runtime_document`,
`extract_document_payload`, `render_document_markdown`, `render_model_with_roundtrip`,
`docs show`, `GET /document`, `read_document` en MCP), y `fields_read`/`sections_read` son
`documents_read` con `parts`: una sola puerta, un formato por llamada.

### Anclas

| Primitiva | Efecto | Entrada | Salida | Errores propios |
|---|---|---|---|---|
| `anchors_attach` | escribe (1) | `{"doc":dir, "source":ruta, "selector":{sección\|símbolo\|selección}}` | `{"anchor":<id>, "fingerprint"}` | `missing` (1) si la parte no existe |
| `anchors_resolve` | lee | `{"anchors":[ids]}` o `{"doc":dir}` | `{"anchors":[{id, state:"intact\|moved\|loose", fingerprint_now?}]}` | estado, no error: `loose` es un dato (P3) que `validate` convierte en hallazgo |

### Modelos y ontología

| Primitiva | Efecto | Entrada | Salida | Errores propios |
|---|---|---|---|---|
| `models_declare` | escribe (1) o externo (si genera el archivo de código) | **payload JSON de la declaración**: `{"class", "kind":"class\|property", "fields":[{path,datatype,cardinalidad,patron}], "template"?, "base"?, "relations"?, "shape":{...SHACLCore}}` | `{"class", "draft":bool}` | `validation` (3): forma ilegible o clase no declarada en la ontología (semantic §5) |
| `models_read` | lee | `{"class":nombre}` | `{"shape", "fields":[...], "template_anchors":[...]}` (una sola descripción) | `missing` (1) |
| `models_remove` | escribe (1) | `{"class":nombre, "confirm":true}` | `{"class", "retired":true}` | `conflict` (4): hay documentos vivos de esa clase sin declarar qué pasa con ellos |

Los tres vocabularios de «qué verbos hay» (predicados del store, `RelationTypeDoc`, atributos
del modelo) se unifican en `models_declare` con `kind:"property"`, como ya propone la fila
`§9` del modelo semántico: una propiedad con su forma. La declaración es JSON; que además
genere el archivo Python del modelo es un efecto externo declarado de la cara que lo pida, no
de la primitiva.

### Comprobar, transitar, lotes

| Primitiva | Efecto | Entrada | Salida | Errores propios |
|---|---|---|---|---|
| `validate` | lee (el rechazo lo decide quien llama o un hook) | `{"scope":"doc\|model\|edges\|store\|roundtrip", "target"?, "mode"?}` | `{"findings":[{code,severity,subject,message,expected?}]}` — el hallazgo ya trae su explicación; no hay `rules_explain` aparte | `rejected` (3) solo si la entrada no se puede evaluar |
| `transitions_apply` | escribe (1) | `{"from":nodo, "edge":relación, "expected_version"?}` | `{"taken":true, "effects":[...], "findings":[...]}` | `RuleViolation` (3) si el predicado de la transición no se cumple, sin aplicar nada |
| `changes_propose` | lee | `{"changes":[<cambios de facts/documents_patch>], "checks":[...]}` | `{"plan":[...], "rejections":[...]}` | rechazo como dato, no como error |
| `changes_apply` | escribe (1) | `{"plan":<id o lista>, "expected_version"?}` | `{"applied":[ids], "batch":<id>, "alerts":[...]}` | atómico: si una arista no calza con su forma (`EdgeRejection`), no escribe nada |
| `changes_undo` | escribe (1) | `{"batch":<id>}` | `{"undone":[ids]}` | `missing` (1) si el lote no existe |

### Búsqueda y exportación (Anillo 3)

| Primitiva | Efecto | Entrada | Salida | Errores propios |
|---|---|---|---|---|
| `search_text` | lee | `{"corpus":"store\|repo", "query":"...", "mode":"texto\|regex\|glob", "limit":n}` | `{"hits":[{file,line,text,doc?}], "scope"}` | ver §5: es candidata y su sitio es decisión de JP |
| `projection_export` | lee | `{"format":"turtle\|trig\|node-link", "include":["facts","provenance"]}` | `{"format", "content"}` o una ruta declarada | `rejected` (3) si pide un formato no declarado |

## 4. Paso 2 y paso 5: las cuatro listas

Clasificación de las 138 filas de la taxonomía (en los datos: clave `classification`).
Resultado: **66 filas son primitivas** (colapsan en las 24 de §3), **31 son composición**
(recetas, §7), **22 operación**, **3 búsqueda**, **6 instalación y salud**, **10 mueren**.

### Lo que muere (10 filas)

- `addresses_read` y todo el grupo `legacy` con sus alias (`ls`, `get`, `glob`, `raw-find`,
  `recover`, `compose`): ya lo reemplazaron `documents_read`, `navigate` y `documents_patch`.
- Los siete `predicates_*`: un solo vocabulario de enlace, el de `models_declare`
  (`kind:"property"`). Sus archivos de predicados se migran una vez, como receta (§7).
- `stores_migrate_hashes` y `stores_migrate_layout`: migraciones de una vez; un store viejo
  se reconstruye (ya lo dice `docs/spec/mecanismos/borrar-y-unificar.md`).

### Instalación y salud: fuera de la CLI, a setup o make (6 filas)

`stores_init`, `stores_declare`, `stores_build`, `stores_scaffold`,
`stores_install_package`, `stores_merge_driver`. Preparan la máquina o el repo y no hablan del
grafo. `stores_init` sigue existiendo como paso de setup, no como comando del catálogo.

### Operación: doctor, derivadas y git (22 filas)

Para cada una: qué estado la hace necesaria, si se dispara sola (hook,
`docs/spec/abiertos/hooks.md`: disparador, condición, efecto) o qué decisión humana pide.

| Entrada | Estado que la pide | Destino |
|---|---|---|
| `stores_check` | salud del store dudosa | **hook** tras escribir y en lectura con `scope.stale`; la decisión humana es solo si un hallazgo `error` bloquea |
| `stores_update`, `stores_rebuild_index`, `edges_rebuild`, `edges_mark_stale`, `models_reindex`, `relation_types_init` | lo derivado quedó atrás de lo declarado | **hook**: se disparan al detectar el desajuste (absorber una edición externa válida relee ese documento, no todo); sin decisión humana |
| `stores_changes`, `stores_fingerprint`, `stores_recent_writes`, `stores_require_hash`, `stores_exists` | señales para quien automatiza | **hook/lectura interna**: alimentan `validate` y `scope`; no son comandos |
| `stores_init_hook_check` | el hook pre-commit que instala el setup | **hook** interno, oculto por construcción |
| `edges_rewrite` | un tipo de relación cambió de nombre/destino | comando de operación con decisión humana: reescribe texto ajeno en masa (es reparable, no automático) |
| `stores_reconcile`, `stores_catalog_find` | el catálogo de esta máquina quedó viejo | operación: escribe fuera del store |
| `documents_move`, `documents_history` | `git mv` y `git log` sobre los archivos | **receta de operación** (§7): el efecto externo es de git; sldb solo repara anclas y enlaces después |
| `selfdoc_scan`, `selfdoc_sync`, `selfdoc_check` | la referencia de la CLI quedó vieja | herramienta de desarrollo en `tools/`, no operación del producto |

Las mutaciones que hoy no están claras se resuelven así: `edges_rewrite` es reparación
(operación), `stores_update/rebuild_*` son hooks, y lo demás o es primitiva o muere. Ninguna
queda como comando nuevo en la CLI.

### Búsqueda: aparte (§5)

`search`, `repo_text_search`, `sections_find`. Detalle en §5.

## 5. Paso 6: búsqueda, medir antes de diseñar

Lo medido en esta corrida (solo lectura): qué llaman los consumidores de verdad, por grep de
sus fuentes. Resultado: **ningún consumidor llama a la búsqueda de sldb**. Quien necesita
«los documentos con este tag» llama a `select_documents` (3 usos en un consumidor, contados
por `api.<nombre>` en sus fuentes); quien necesita un camino entre nodos llama a `graph_path`.
La única mención a `find` como búsqueda es un comentario que cita `sldb find <tag> --in
semantic` como vocabulario. Es decir: la búsqueda semántica que ya se usa es `navigate` con
predicado, y la búsqueda por texto hoy la hace el agente con herramientas ajenas.

Lo que **no** se midió y no se inventa: los transcripts de agentes ni cuándo se prefiere
`grep` y por qué. Eso es trabajo del paso 6 antes de implementar, y queda como tarea previa
a la del servidor (medir en los logs del workspace y en transcripts, con el mismo grep, y decidir con
datos cuánto es navegación y cuánto texto). La propuesta mientras tanto: `search_text` como
primitiva de Anillo 3 con la ficha de §3, separada de `navigate` pero con el mismo sobre; y
`repo_text_search`/`explore` salen del store (buscan también fuera de él): son esa primitiva
con `corpus:"repo"`, no un comando aparte. → **Pendiente de JP** (§9, decisión 3).

## 6. Paso 4: el catálogo se prueba con los usos reales

Cada uso frecuente, escrito solo con primitivas (las recetas completas están en §7):

| Uso real (fuente) | Se escribe con |
|---|---|
| Flujo de escritura y 17 lecturas del test de uso completo (`test/bases/sldb/cli/test_cli_full_use.py`, su dict `OPS`) | `text_*`, `models_declare/read`, `documents_write/patch/read`, `navigate`, `changes_*`, `validate`. Todo lo que `OPS` nombra tiene fila; `stores_init/check/update` son setup/hook (§4), no primitivas |
| Registrar modelos y sellar relaciones al levantar un store (arranque de consumidores vía la API pública) | setup (`stores_init/build/install_package`) + `models_declare`, `facts_assert` |
| Salud de un desk al leer (un consumidor llama hoy a `check_store`) | `validate` (`scope:"store"`) — y lo que absorbió al leer va en `warnings`/`scope.stale`, declarado |
| Ciclo de vida de una tarea: transiciones con predicado y efectos (un consumidor lee hoy las que «sostienen» un estado y aplica la transición) | `navigate` + `transitions_apply` |
| Grafo de proyecto y snapshot para una interfaz (un consumidor construye el grafo proyecto/archivos y otro pide el snapshot) | `navigate` + `projection_export` |
| Extraer hechos de código, anclarlos y aplicarlos en lote (extracción de un consumidor: hechos de código → anclas → lote) | `anchors_attach` + `facts_assert` dentro de `changes_propose/apply` |
| Vistas y notaciones: resolver una vista y exportarla (varios consumidores) | receta: `navigate`/`query_execute` + `projection_export`; la vista declarada es un documento (`documents_write`), su evaluación no es primitiva |
| Equivalencias y padres semánticos; árbol de tags | `facts_assert/retract` (`skos:broader`/`exactMatch`) + `navigate`; el árbol es una receta de navegación, no una primitiva |

Huecos que la prueba encontró (ninguno pide una primitiva nueva):

1. `documents_move` y `documents_history` son efectos **externos** (git): quedan como receta
   de operación, no como primitivas del grafo (§4).
2. Los análisis de grafo (`path`, `cycles`, `order`, `components`, `central`, `similar`) se
   escriben iterando `navigate` en código del agente: son recetas (§7), más largas que una
   llamada pero sin estado propio. kimun ya los tiene como funciones de lectura de su SDK
   (§8): si el código del agente los necesita seguido, la respuesta es una librería de
   código mode, no once comandos.
3. El árbol de tags y `tags_namespaces`: navegación recursiva y lectura de clases; receta.

Una primitiva que ningún uso llama: ninguna de las 24 sobra en esta pasada, pero `query_execute`
es la más débil en uso real de sldb hoy (manda el predicado `where` dentro de `navigate`); su
justificación es el cruce con kimun (§8) y está marcada «Pendiente de JP» (decisión 1).

## 7. Recetas de composición (código que solo llama primitivas)

Escritas como las escribiría un agente en code mode. Son ejemplos, no comandos.

```python
# Llevar un archivo existente al store (reemplaza a documents_track)
node = facts_assert([{"r":"type","a":doc_id,"b":"<Clase>"}])
anchors_attach({"doc": doc_id, "source": ruta, "selector": {"file": True}})
documents_write({"doc": doc_id, "payload": text_extract({"model": forma, "text": leer(ruta)})})

# Árbol de un tag (reemplaza a tags_tree): navegar hacia abajo sin primitiva nueva
abierto, arbol = [tag], {}
while abierto:
    hijos = navigate({"from": abierto.pop(), "follow": ["skos:broader"], "depth": 1})

# Mover un documento (reemplaza a documents_move): git afuera, sldb repara adentro
ejecutar(["git", "mv", vieja, nueva])
validate({"scope": "store"})                      # qué quedó loose/unresolved
documents_patch({"doc": doc, "set": ...})         # reescribir solo los enlaces rotos

# Una transición de ciclo de vida (reemplaza al par leer/aplicar de hoy)
navigate({"from": tarea, "follow": ["transition"], "where": "<predicado>"})
transitions_apply({"from": tarea, "edge": destino})

# Resolver una vista: la vista es un documento; evaluarla es navegar y exportar
vista = documents_read({"doc": vista_id, "format": "payload"})
filas = navigate({"from": vista["subject"], "follow": vista["follow"]})
projection_export({"format": "node-link", "include": filas})
```

## 8. Paso 7: cruce con kimun

kimun ya publica su catálogo como código (`kimun.ops.sdk`, 67 funciones con firma y permiso)
y su sobre (`kimun.ops.envelope`). Columna kimun verificada en solo lectura `@e77f39a1`.
«Parcial» = existe el equivalente con otra forma: al implementar se anota quién se mueve; esta
etapa no lo decide (paso 7 de la metodología).

| Primitiva | sldb hoy | kimun | Resultado |
|---|---|---|---|
| `facts_assert` / `facts_retract` | `apply_batch`; equivalencias | `db/transact`, `retract-source-files` (kernel) | parcial en los dos; la forma triple es la misma (semantic §2) |
| `nodes_read` / `navigate` | `select_documents`, `edges_*` | `about`, `graph-neighborhood`, `members-under` (SDK) | está en los dos |
| `query_execute` | predicado `where` | `sparql` sobre la proyección TriG + Datalog `q` | está en los dos, dialectos distintos → decisión 1 |
| `documents_read/write` | payload JSON (`contracts/schemas/sldb_document_payload.schema.json`) | `read-document`/`project-document`, `write-file!` (SDK) | parcial: kimun parte en bloques, sldb en payload |
| `documents_patch` | solo CLI (`fields`) | — (edita bloques) | solo sldb |
| `documents_untrack` / `documents_delete` | sí | — | solo sldb |
| `text_extract` / `text_render` | sí (sin store) | `extract`/`render` directos | en los dos, con el mismo nombre de salida |
| `anchors_attach` / `anchors_resolve` | parcial (API sin CLI) | `(at …)` + `anchors`/`certainty` (SDK) | parcial |
| `models_declare` | clases Python + borradores | `def-projection` + `declare-add!` | parcial: fuentes distintas → decisión 4 |
| `models_read` | `describe_model` | `fields-from-shape` | parcial |
| `models_remove` | `remove_model` | sin equivalente directo | solo sldb |
| `validate` | `rules_check`, `check_edges` | `validate-shapes`, `check-types` | en los dos |
| `transitions_apply` | `take_transition` | máquina SCXML + hooks (librería) | parcial |
| `changes_propose/apply/undo` | `plan_batch/apply_batch/undo_batches` (+ MCP) | `proposals`, `accept-proposal`, `reversibility` (SDK) | parcial |
| `search_text` | `find` | solo `list-files`/`read-file` | solo sldb (y se la usa poco, §5) |
| `projection_export` | `semantic-export`, snapshot | `export-rdf`, `export-spec` | en los dos |

Solo en kimun (sin primitiva acá, a propósito): `members-under` (es `navigate` con la regla de
pertenencia del SDK: receta), los análisis de grafo del SDK (`graph-cycles`, `graph-order`,
`graph-components`, `graph-central`, `graph-similar`: recetas, §6), `decompose-doc`/
`recompose-doc` (la forma bloque de `documents_read/write`: la proyección ya los cubre),
`export-check`/`projection-report` (son `validate` con otro nombre) y el detector residente
(`kimun.ops.detector`: es la lista de operación de §4 ya andando en kimun; es la evidencia de
que esos hooks son el destino correcto).

## 9. Decisiones para JP («Pendiente de JP»)

Solo donde hay una decisión real. Con opciones y recomendación, como en el modelo semántico.

1. **Dialecto de `query_execute`.** (a) SPARQL como única superficie portable; (b) solo el
   predicado `where`/Datalog interno; (c) ambos: SPARQL afuera, Datalog adentro.
   **Recomendación: (c)** — es lo ya aprobado en semantic §6 (SPARQL portable, Datalog interno).
2. **`documents_write` y `documents_patch`, ¿una o dos?** (a) dos primitivas, un resultado cada
   una; (b) una con `mode:"payload\|patch"`; (c) solo patch (el payload entero es un patch
   desde vacío). **Recomendación: (a)** — un parámetro que cambia lo que devuelve ya obligó a
   partir `apply_batch` en `docs/spec/mecanismos/borrar-y-unificar.md` §7.
3. **`search_text`: ¿primitiva o librería?** (a) primitiva de Anillo 3 en el catálogo, servida
   por una librería; (b) fuera del catálogo: el agente usa su herramienta de texto y
   `navigate` cubre lo semántico; (c) no hacer nada. **Recomendación: (a)**, a condición de la
   medición del paso 6 (§5) antes de implementar el servidor.
4. **Fuente de la declaración de un modelo.** (a) el payload JSON es la única fuente y el
   código se genera; (b) la clase de código sigue siendo la fuente y el JSON es su forma
   exportada; (c) las dos, con el JSON canónico y un adaptador que compila la clase a JSON.
   **Recomendación: (c) ya, (a) como destino** — los consumidores declaran hoy con clases de
   código (§6); exigirles el salto a JSON antes de que exista la cara nueva rompería el paso 4.
5. **Granularidad de `facts_assert`.** (a) la proposición triple genérica (un solo verbo para
   nodos, relaciones y tags); (b) crear/leer/cambiar/borrar tipado por clase; (c) (a) adentro y
   (b) como azúcar de code mode generado desde la ontología.
   **Recomendación: (a) adentro, (b) generado** — el kernel de kimun ya habla de proposiciones
   `(R A B)` con `how/by/at` (semantic §2), y el azúcar por clase sale de la forma declarada
   sin duplicar el kernel.

## 10. Paso 8: concilio — pendiente, declarado

El paso 8 (tres agentes con memoria limpia clasificando una muestra y rompiendo el catálogo)
**no se ejecutó en esta corrida** y no se simula: un informe del concilio inventado sería peor
que su ausencia. Queda como paso previo a la aprobación de JP, con el protocolo de la
metodología: muestra del inventario clasificada por cada agente con las preguntas del paso 2;
cada agente intenta escribir un uso razonable que el catálogo no pueda; un agente nuevo, solo
con el catálogo, resuelve tres tareas reales. Si el concilio no es el cuello de botella,
JP puede aprobar sin él (la metodología dice que lo que salga del concilio vuelve a JP, no
que lo bloquee); pero el `Done When` de la tarea lo nombra, así que se deja dicho.

## 11. El número y lo que sigue

- Entradas hoy: **138 filas** de operación en la taxonomía (238 nombres API + 140 hojas CLI +
  62 rutas + 16 herramientas, con solapes entre caras).
- Primitivas: **24**. Recetas (composición): 31 filas. Operación: 22. Búsqueda: 3.
  Instalación y salud: 6. Muere: 10. Las 138 filas están clasificadas en
  `contracts/primitive_catalog.json` (clave `classification`), y esa clasificación es
  comprobable contra la taxonomía de hoy.
- La CLI humana que viene después es un cliente fino (pocos nombres, §4 sale a setup/make/
  hooks/`tools/`): no define operaciones.

Después de que JP apruebe o corrija (y, si JP lo pide, el concilio), las tareas que se crean
son las del paso 9 de la metodología: el servidor fastmcp con este catálogo y code mode
encendido, la CLI nueva como cliente, y el borrado de lo viejo con los consumidores
actualizados. Ninguna empieza antes.

## Fuentes verificadas

sldb (`origin/main@288413160`): `docs/architecture/command-taxonomy.md`,
`docs/architecture/semantic-model-design.md`,
`docs/architecture/one-command-taxonomy-served-by-fastmcp.md`,
`docs/architecture/cli-extension.md`, `docs/spec/mecanismos/metodologia-rediseno-de-comandos.md`,
`docs/spec/mecanismos/borrar-y-unificar.md`, `docs/spec/mecanismos/estado-y-git.md`,
`docs/spec/abiertos/hooks.md`, `docs/spec/estructuras.md`,
`docs/spec/principios/fundamentos.md`, `test/project/test_command_taxonomy.py`,
`test/bases/sldb/cli/test_cli_full_use.py`, `components/sldb/api/__init__.py`, `bases/sldb/cli/`,
`bases/sldb/mcp/mutability.py`, `components/sldb/core/exceptions/`,
`contracts/schemas/sldb_document_payload.schema.json`,
`contracts/modulos_por_revisar.toml`, salida de `sldb --help`.

kimun (`~/proyectos/kimun@e77f39a1`, solo lectura): `kimun/src/kimun/ops/sdk.cljc` (`sdk-catalog-entries`),
`kimun/src/kimun/ops/envelope.cljc`, `kimun/src/kimun/ops/author.cljc`, `kimun/src/kimun/ops/detector.cljc`,
`kimun/src/kimun/kernel/graph/db.cljc`, `kimun/src/kimun/face/cli/main.cljc`,
`kimun/docs/v2/06-superficies-y-cli.md`, `kimun/docs/v2/16-modelos-como-subgrafos.md`,
`kimun/docs/v2/17-estandares.md`.

Consumidores (solo lectura, para §5 y §6; no se nombran desde el código de sldb): grep de
`api.<nombre>`, `sldb.api` y `sldb find` en las fuentes de los consumidores del workspace.

## Decisión (2026-12-14)

Delegada por JP. En cada punto de §9 se adopta la recomendación:

1. Dialecto de `query_execute`: **(c)** SPARQL afuera como superficie portable, Datalog adentro.
2. `documents_write` y `documents_patch`: **(a)** dos primitivas, un resultado cada una.
3. `search_text`: **(a)** primitiva de Anillo 3 servida por una librería, condicionada a la medición del paso 6 (§5) antes de implementar el servidor.
4. Fuente de la declaración de un modelo: **(c) ahora, (a) como destino**: la clase de código sigue declarando y un adaptador la compila al JSON canónico.
5. Granularidad de `facts_assert`: **(a) adentro, (b) generado**: la proposición triple en el kernel y el azúcar por clase generado desde la forma declarada.

El concilio del paso 8 (§10) no bloquea la implementación: se hace sobre la primera versión servida del catálogo, con su muestra de usos reales.
