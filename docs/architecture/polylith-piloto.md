# Piloto Polylith en sldb: ports como componente, cli como base

Piloto (tema loose, namespace `sldb`): `sldb.ports` es un componente en
`components/sldb/ports` y `sldb.cli` una base en `bases/sldb/cli`. Ya no queda
nada en src/sldb: `sldb` es un paquete namespace (PEP 420) formado por las
porciones de `components/` y `bases/`, sin `__init__.py` de raíz ni
reexportes — los nombres públicos se piden a `sldb.api` o al módulo dueño
(`from sldb import …` dejó de funcionar). `sldb.ports…` y `sldb.cli…` se
importan igual que siempre. La configuración vive en `workspace.toml` y el empaquetado
usa hatchling + `hatch-polylith-bricks`, con los bricks declarados en
`[tool.polylith.bricks]` de `pyproject.toml`.

## Qué hizo falta para que la mezcla funcionara

La mezcla bricks + src/sldb **no** funciona tal cual, y conviene que quede
escrito por qué:

- src/sldb/__init__.py era un paquete regular (tiene `__init__.py` con los
  reexportes perezosos de la raíz). Un paquete regular en el `sys.path` tapa
  las porciones namespace de las otras raíces en cualquier orden: sin mezclar,
  `sldb.ports` no se encuentra aunque `components` vaya antes que `src`
  (verificado en un árbol mínimo antes de tocar el repo).
- La salida es el mecanismo estándar de namespace packages de la stdlib:
  `__path__ = pkgutil.extend_path(__path__, __name__)` en el `__init__.py` de
  la raíz. Suma las porciones `sldb` que haya en el resto del `sys.path`. En
  el wheel instalado hay una sola raíz y no suma nada.
- La instalación editable de Hatch suma las raíces vía `dev-mode-dirs`
  (`src`, `components`, `bases`); por eso un subprocess que solo pone `src`
  en su `PYTHONPATH` sigue encontrando los bricks **si el paquete está
  instalado editable**. Sin instalar, un checkout necesita las tres raíces
  en el `PYTHONPATH` (así lo hacen `pyproject.toml` —`pythonpath` de pytest—
  y `tools/check.sh`).
- El wheel se verificó construyéndolo e instalándolo en un entorno limpio:
  trae `sldb/ports` (12 archivos), `sldb/cli` (215) y los datos del paquete
  (`assets/skills`, `examples/reference_bundle`, `notations/palettes`), y
  `sldb --help` funciona desde ese venv.

Las puertas de estructura siguen mirando las tres raíces sin cambiar sus
cifras: se adaptaron las rutas de `tools/check_layers.py` y
`tools/check_axes.py` (las rutas del contrato son lógicas —`ports/git.py`— y
se resuelven en cualquiera de las tres raíces), más las de identidad,
superficie y afirmaciones. Salidas idénticas a `origin/main`, incluidos los
dos fallos preexistentes que ya traía esa revisión (`--rings` y `--size` de
`check_axes.py`; identidad: 14 violaciones, las mismas). Al rebasar sobre
el `origin/main` posterior al piloto, `check_layers.py` conserva además el
filtro `TYPE_CHECKING` de ese avance (46 aristas, 2 ciclos contados).
`test/project/test_clean_code_rules.py` ahora barre también `components/` y
`bases/`: las reglas siguen aplicando a todo el paquete.

## Lo medido

Entorno: checkout en SSD, venv propio con `polylith-cli` (extra `dev`).

| Comando | Resultado | Tiempo |
|---|---|---|
| `poly info` | 1 componente (`ports`), 1 base (`cli`), 0 proyectos | 0,35 s |
| `poly check` | exit 0, sin salida | 0,29 s |
| `poly diff --since HEAD --bricks --short` (tras tocar solo `ports`) | `ports` | 0,44 s |
| `poly test diff --since HEAD` (tras tocar solo `ports`) | 0 bricks afectados | 0,48 s |
| `pytest tests/ports` (selección afectada) | 12 passed | 1,8 s |
| `pytest -n 4 tests/` (suite entera) | 4137 passed y solo fallos preexistentes de `origin/main` (medido antes de rebasar sobre el avance R6; tras el rebase la validación acotada se repitió con el mismo resultado) | 795 s |

Notas de la medición, que son el hallazgo del piloto:

1. **`poly check` pasa pero no ve src/sldb.** Solo conoce bricks: `ports` y
   `cli`. Todo el resto del paquete no es un brick, así que los imports de
   `cli` hacia `sldb.api`, `sldb.store`, etc. no se contrastan contra nada.
   Es un verde parcial: valida los dos bricks y su grafo entre ellos, no el
   sistema.
2. **`poly test diff` no es el selector de tests para un cambio de fuente.**
   Reacciona a cambios en los *tests*: tras tocar solo código de `ports`
   reporta 0 afectados (estrategias `imports` y `path`). El selector que sí
   responde a la fuente es `poly diff --bricks` (`ports`, 0,44 s). El flujo
   útil hoy es: `poly diff --bricks` → correr los tests del brick
   (`test/components/sldb/ports`: 1,8 s contra 795 s de la suite entera, ~440×).
3. **Sin `--since`, `poly diff` no encuentra referencia en este repo**
   («No matching tags or commits found») pese a que existen tags `v0.1.x`.
   Hay que pasar `--since` explícito (o un tag que case con los patrones de
   `workspace.toml`).
4. `poly diff --bricks --deps` tras tocar `ports` sigue diciendo solo
   `ports`, aunque la base `cli` importa `sldb.ports.git`: las dependencias
   que reporta no incluyen a la base que consume el componente. El grafo
   brick→brick existe, pero el `--deps` de hoy no lo muestra hacia bases.

## Propuesta de cortes (sin ejecutar)

Objetivo: 9 componentes + 4 bases. Los nombres salen de los ejes y unidades
ya declarados en `contracts/layers.toml`; ningún corte es nuevo de dibujo.

Componentes (9):

1. `ports` — hecho en este piloto (eje `puertos`, k0).
2. `errors` — eje `errores`: `core/exceptions`. `needs = 0`: el candidato
   más limpio a salir primero, como `ports`.
3. `graph` — eje `grafo`: `store/graph`, `core/ir/graph_view`, análisis de
   `api/graph`.
4. `query` — eje `consulta`: `store/query_engine`.
5. `links` — eje `enlaces`: el paquete `links` y su lectura del texto.
6. `models_base` — eje `modelos_base`: los tipos documento base. **Bloqueado
   por el ciclo de abajo.**
7. `documents` — ejes `documentos` + `lotes`: lectura/escritura de documentos
   y transacciones sobre el store.
8. `notation` — eje `notacion`: specs, paletas, vistas como vocabulario.
9. `code_facts` — ejes `code` + `selfdoc`: hechos de código y de la propia
   CLI como superficie derivada (punta, `needed_by` bajo).

Bases (4):

1. `cli` — hecha en este piloto.
2. `mcp` — el servidor MCP (eje `mcp`, anillo faces): expone `sldb.api` por
   stdio; es una base natural con entry point propio.
3. `resident` — el proceso residente y su cliente delgado (eje `residente`):
   transporte, no capacidad.
4. `serve` — extraer `cli/serve` como base propia: hoy vive dentro de la
   base `cli`, pero su entry point (`sldb serve`) es un proceso HTTP largo,
   con ciclo de vida distinto al de los comandos cortos.

### Después: partir `api`

Recién con `ports`, `errors` y `graph` fuera, partir `api/` en componentes
por subpaquete, en este orden (de la punta al centro): `schema` →
`documents` → `edges` → `anchors` → `tags` → `rules` → `views` → `stores`.
Son los subpaquetes que `contracts/layers.toml` ya agrupa en ejes
(`api/schema`, `api/documents`, `api/edges`, `api/anchors`, `api/tags`,
`api/rules`, `api/views`, `api/stores`); `stores` va último porque compone
casi todo (`admin_del_store` es la punta que más usa).

### El ciclo a cortar primero: core ↔ models

`contracts/layers.toml` ya lo nombra: el núcleo (`core`, `models`, `runtime`)
está en una sola capa porque render ↔ tipos ↔ extracción se importan entre
sí, y queda una entrada `pending` (`models → runtime`, import diferido en un
método). Ningún componente de esa capa se puede extraer solo mientras el
ciclo viva — y `poly check` ni siquiera lo ve, porque `core`/`models` hoy no
son bricks. Orden propuesto:

1. Sacar `errors` (sin el ciclo) y `ports` (hecho): dejan de depender del
   núcleo y el grafo de bricks empieza a decir algo.
2. Cortar `models → runtime` según la reparación ya escrita en el contrato
   (mover la extracción a quien ya depende de ambos, o inyectarla): es la
   arista minoritaria del ciclo. La otra arista, `core → models` del
   renderizador, ya se cortó en paralelo a este piloto (entrada `R6` de
   `contracts/layers.toml`: el import bajó a `TYPE_CHECKING`).
3. Recién ahí, `models_base` y `core` como componentes separados; antes,
   serían un solo brick con dos nombres.

### Qué no probó este piloto

- Que `poly check` apruebe el sistema: aprueba dos bricks. Recién cuando
  `errors`/`graph`/`query` sean bricks su veredicto empezará a morder.
- `poly test diff` como selector de tests por cambio de fuente: no lo es
  (punto 2 de la medición). Si se quiere selección automática tras tocar un
  brick, el camino es `poly diff --bricks` + mapa brick→`tests/<brick>`, que
  hoy existe solo para `ports` y `cli` (los tests están agrupados por
  paquete, no por unidad: la deuda `auditoria` ya declarada en el contrato).

## Migración completa (2026-12-15, rama `ember/polylith-full`)

La migración entera se hizo por pasos, cada uno commiteado con su suite
acotada en verde y empujado: (a) `code` y `notations` a componentes;
(b) `core`, `models` y `runtime`; (c) `store` y `links`; (d) `api` sin
partirlo; (e) `mcp`, `resident` y `selfdoc` a bases (`cli` ya era base);
(f) `assets` y `examples` al brick que los usa; (g) tests por brick;
(h) esta medición. Todo con `git mv`; ningún import de paquete cambió
(las únicas rutas nuevas son los datos de `sldb init`, ahora
`sldb.cli.assets.skills` y `sldb.cli.examples.reference_bundle`, y los
imports entre tests, que pasan al módulo bare de su brick).

Resultado: 9 componentes (`ports`, `code`, `notations`, `core`,
`models`, `runtime`, `store`, `links`, `api`) y 4 bases (`cli`, `mcp`,
`resident`, `selfdoc`) bajo el namespace `sldb`, tema loose. Los tests
viven donde python-polylith los reconoce: `test/components/sldb/<brick>`
y `test/bases/sldb/<base>`; lo que cruza bricks o es de arquitectura
queda en `test/project/` (con `fixtures`, `eval`, `perf`, `security`,
`segments`, `matching`) y el `conftest` raíz en `test/conftest.py`.

### Lo medido

| Comando | Resultado | Tiempo |
|---|---|---|
| `poly info` | 9 componentes, 4 bases, 1 development, los 13 bricks en verde | 0,3 s |
| `poly check` | exit 0, sin salida (los ciclos `models↔runtime` y `links↔store` quedan como aviso informativo de `poly deps`, igual que en `check_layers`) | 0,3 s |
| `poly diff --since HEAD --bricks --short` tras tocar solo código de `ports` | `ports` | — |
| `poly test diff --since HEAD --short` tras tocar solo código de `ports` | vacío (0 bricks) | — |
| `poly test diff --since HEAD --short` tras tocar solo un test de `ports` | `ports` | — |
| `pytest test/components/sldb/ports` | 12 passed | 1,9 s |
| `pytest -q -n 4` (suite entera, esta rama) | 4126 passed, 17 failed, 41 skipped, 1 xfailed en la primera corrida; tras corregir 3 rutas de tests que leían tests/... (catálogo de `spec_catalog_sync`, fixtures de gobernabilidad y el `pythonpath` del proceso externo de `test_serve_cache_externo`), las áreas afectadas re-corren en verde y quedan 4140 passed con solo los 3 fallos preexistentes de `origin/main` | 763 s |
| `pytest -q -n 4` (`origin/main`, worktree limpio) | 4140 passed, 3 failed, 41 skipped, 1 xfailed | 893 s |
| `tools/check_layers.py` y `tools/check_axes.py` | salida idéntica a `origin/main` (diff vacío, incluidos los 2 ciclos contados y las notas de deuda) | — |
| `bash tools/check.sh --fast` | mismas puertas en fallo en ambas ramas (`núcleo aislado identidad anillos tamaño`, preexistentes); la única diferencia en la salida son los prefijos de ruta en los tracebacks (`components/sldb/...` en vez de src/sldb/...). `check_identity.py` se adaptó a las tres raíces para que su salida también sea idéntica | — |
| wheel (`python -m build`) | trae los 13 bricks bajo `sldb/` con sus datos (`cli/assets/skills/sldb.md`, `cli/examples/reference_bundle/…`, `notations/palettes/default.yml`); instalado en un venv limpio: `from sldb import StructuredNLDoc`, `sldb --help` y `python -m sldb --help` funcionan | — |

Los 3 fallos preexistentes, iguales en ambas ramas y con la misma
causa: 2 de `test_check_axes_anillos.py` (import hacia
`api.stores.store_declaration` fuera de la lista de deuda) y 1 de
gobernabilidad (`test_the_report_is_the_same_for_the_same_input`
necesita el módulo externo `cohesion`, que no está en el repo).

Notas de la medición:

1. **`poly test diff` sigue sin reaccionar a cambios de código fuente**
   (solo a cambios en los tests), como ya midió el piloto. Tras tocar
   `ports` (fuente) el selector que responde es `poly diff --bricks`
   (`ports`); tras tocar un test de `ports`, `poly test diff` también
   selecciona `ports`. El criterio «`poly test diff` tras tocar `ports`
   selecciona un subconjunto» se cumple tocando tests, no tocando
   fuente: es el comportamiento de la herramienta, no de este árbol.
2. **`poly check` ahora sí ve el sistema entero**: los 13 bricks, con
   el grafo completo entre ellos (incluidos los dos ciclos que
   `check_layers` ya contaba como deuda).
3. La selección útil por brick queda: `poly diff --since HEAD --bricks`
   → `pytest test/components/sldb/<brick>` (o `test/bases/sldb/<base>`).

### El bloqueo: la raíz `sldb` no puede ser namespace puro sin perder su API

Queda sin cumplir un punto del Done When: **sigue existiendo
src/sldb/**, reducido a `__init__.py` (`__main__.py` ya vive en la
raíz de la porción namespace de la base, `bases/sldb/__main__.py`: en
el checkout editable lo encuentra el `extend_path` de la raíz y en
el wheel lo suma un `force-include` de `pyproject.toml`, así que
`python -m sldb` funciona en ambos; y ningún archivo de
`components/`, `bases/` ni `test/` hace ya `from sldb import …` —
usa el módulo dueño o `sldb.api`, y un test lo prohíbe), y el
`pkgutil.extend_path` del piloto sigue ahí. No es un resto sin mover:
es la raíz del paquete, y hay una razón mecánica, verificada en
árboles mínimos fuera del repo:

- Los 13 bricks son porciones namespace de `sldb` en dos raíces
  (`components/`, `bases/`). Si cualquier porción lleva un
  `__init__.py`, Python lo toma como paquete regular y **tapa** las
  demás porciones (PEP 420): `sldb.cli` deja de encontrarse aunque
  `components` vaya primero en `sys.path`. Lo mismo pasa con el
  finder editable de hatchling declarando la raíz como `packages`
  y los bricks como `dev-mode-dirs`: gana la raíz regular.
- La raíz lleva los reexportes perezosos públicos
  (`from sldb import StructuredNLDoc`, `SLDBRenderer`, …; los usos
  internos ya migraron a las rutas canónicas, quedan los de
  consumidores externos) y hace funcionar `python -m sldb` vía el
  `__main__.py` de la base apuntado arriba. Sin
  `__init__.py` no hay dónde ponerlos: un namespace package no
  ejecuta código.
- En el wheel no hay problema (una sola raíz): el `__init__.py`
  viaja en src/sldb y todo funciona, como se midió arriba. El
  problema es solo el checkout editable, donde las porciones viven
  en raíces distintas.

Opciones para cerrarlo, a decisión de JP (no se inventó un rodeo
fuera de la herramienta):

1. **Aceptar el parche** (estado actual): src/sldb/__init__.py
   suma las porciones con `pkgutil.extend_path`. Es el mecanismo
   estándar de la stdlib para esto; en el wheel no suma nada.
2. **Soltar la API de raíz**: borrar el `__init__.py` perezoso,
   reescribir los ~251 usos internos y de tests a las rutas
   canónicas (`sldb.models.structured_doc`, `sldb.api`, …) y asumir
   la ruptura para consumidores externos de `from sldb import …`.
   Contradice el «ningún import cambia» de la tarea.
3. **Cambiar de backend** a setuptools con `package_dir` por brick
   (su finder editable mapea cada paquete a su raíz, raíz regular
   incluida): abandona `hatch-polylith-bricks`, que la tarea pedía.
4. **`__init__.py` solo en el wheel** (force-include desde una
   carpeta de packaging): editable y wheel quedan con APIs
   distintas, lo peor de ambos.

**Resuelto (2026-12-15)**: los consumidores externos migraron a
`from sldb.api import StructuredNLDoc`, se borró src/sldb entero (la raíz
perezosa y su `pkgutil.extend_path`) y `sldb` quedó como namespace package:
en el editable, Hatch suma `components/` y `bases/` vía `dev-mode-dirs`; en
el wheel, el hook de `hatch-polylith-bricks` suma los bricks bajo `sldb/`
(`packages = []` a propósito: ningún `.py` entra por ahí, para no duplicar
al hook) y el `force-include` lleva `sldb/__main__.py`. Opción 2 de arriba,
ejecutada. `test/project/test_no_from_sldb_import.py` exige cero imports
desde la raíz.

Salvo este punto, el Done When se cumple: `uv pip install -e .` y el
wheel funcionan, `poly check` pasa viendo los 13 bricks, la suite
entera da los mismos fallos que `origin/main`, y `check_layers` y
`check_axes` dan lo mismo que en main.

## Segundo corte: `api` partido por dominio, fachada que reexporta

Sobre la pila Polylith (9 componentes + 4 bases), `components/sldb/api`
pasa de monolito a fachada: ocho componentes nuevos por dominio, en el
orden rules, tags, anchors, views, schema, stores, edges, documents.
`sldb.api` reexporta exactamente el mismo conjunto público que la base
(250 nombres en `__all__`, fijado por
`test/components/sldb/api/test_api_surface_contract.py` escrito antes
de mover nada); ningún consumidor cambia un import.

| Componente | Módulos que recibe | Tests en su brick |
|---|---|---|
| sldb.rules | `api/rules` | 43 |
| sldb.tags | `api/tags`, `api/semantic` → sldb.tags.semantic, `api/matching` → sldb.tags.matching | 60 |
| `sldb.anchors` | `api/anchors`, `api/code` → `sldb.anchors.code`, `api/segments` → `sldb.anchors.segments` | 64 |
| `sldb.views` | `api/views`, `api/notations` → `sldb.views.notations` (el brick previo `sldb.notations` no cambia) | 72 |
| sldb.schema | `api/schema`, `api/model_create`, `api/model_drafts`, `api/model_registry` como submódulos | 69 |
| `sldb.stores` | `api/stores`, `api/packages` → `sldb.stores.packages`, `api/corpus` → `sldb.stores.corpus` | 106 |
| `sldb.edges` | `api/edges`, `api/graph` → `sldb.edges.graph` | 202 |
| sldb.documents | `api/documents`, `api/records` → sldb.documents.records | 193 |

(Paso intermedio: `2b7fa4e7e` juntó después documents, schema, rules y tags dentro de `sldb.stores`; los nombres sin formato de esta tabla ya no son módulos.)

En `sldb.api` quedan la fachada y ocho archivos sueltos (`actor` no:
bajó a sldb.documents.actor porque importarlo ejecutaba la fachada
entera desde los documentos; quedan `change_translation`,
`changes_ops`, `kimun_bridge`, `kimun_lock`, `mcp`, `search` y
`where`), que cruzan varios componentes y no son de un solo dominio.

### Segunda vuelta: el grafo entre componentes es un DAG

La primera vuelta dejó 13 pares de componentes que se importaban mutuamente
(`check_layers`: 295 ciclos contados). Esta vuelta (rama
`ember/api-split-dag`, rebasada sobre `ember/int-stack` f316c5f21, con
`validate_document` y `extract_template_payload` en el contrato de la fachada:
252 nombres) lo cierra con dos movimientos, sin imports dentro de funciones ni
`TYPE_CHECKING` para esconder aristas (los 424 diferidos que quedan son
preexistentes y la puerta los cuenta igual):

**Juntar lo que es un solo dominio.** `documents`+`schema`+`stores`+`rules`+
`tags` pasan a ser un componente, `sldb.stores`, con subpaquetes
`stores.documents`, `stores.schema`, `stores.rules` y `stores.tags`. No es un
atajo: la puerta de escritura une documents con rules (`check_on_write` en
cada guardado, `on_check` en `stores check`), `stores build` evalúa rules y
corre el corpus con `tags.matching`, y tags evalúa con las builtin rules de
rules. Cortar eso exige rediseñar el hook de escritura (registrar los checks
en el núcleo y que rules se registre al importarse), que es un cambio de
diseño, no un movimiento de archivos; se anota acá en vez de esconderlo.

**Bajar la función al componente de abajo** en el resto de las aristas de
vuelta, cada una en su commit:

| Arista que cerraba el ciclo | Corte |
|---|---|
| `documents→edges` (`load_edge_index`, `model_type_of`, gate de state machine), `stores→edges` (`init_relations`, `rebuild_edges`) | `edge_reading`, `state_machine` y el clúster de relaciones builtin bajan a `sldb.stores`; `edges` los importa de ahí. |
| `stores→edges` (validador de `store_declaration`) | La configuración del grafo de proyecto (12 módulos puros) baja a `sldb.stores.project_graph`; `edges.project_graph` reexporta sus nombres. |
| `rules→anchors` (`rules_on_check` difería `check_doc_anchors`) | `check_doc_anchors` baja a `sldb.stores` (es un chequeo sobre el índice del store); `sldb.anchors` lo reexporta. |
| `rules→edges.graph.analyze.backend_for` | `backend_for` baja a `sldb.stores.declared_store` (solo lee la declaración y arma el backend del paquete `store`); `edges.graph.analyze` lo reexporta. |
| `documents→api` (`document_ast` difería `build_document_ir_json` de la fachada) | Importe directo de `sldb.stores.documents.document_ir_serialization`. |
| `views→api` (22 imports diferidos de la fachada en notations) | Cada nombre se importa de su componente (`stores.*`, `edges.check_edges`) arriba del archivo; `where_matches` baja a `sldb.stores.where_matches` y `sldb.api.where` lo reexporta. |
| `tags.matching→views` (`spec_element`, constantes de spec) | Vocabulario puro de spec: bajan a `sldb.stores` (`spec_element`, `spec_refs`, `spec_sync_constants`); `views` los importa de ahí. |
| `stores→views` (`install_package` sincronizaba notaciones) | Inversión: `install_package` recibe `sync_notation_fn` inyectado; el wrapper `sldb.api.install_package` (la fachada está sobre `views`) conecta `views.notation_sync.sync_notation`. La firma pública vía `sldb.api` no cambia. |

Las capas en `contracts/layers.toml` ahora declaran el orden: `stores` (3) <
`edges` (4) < `views` (5) < `anchors` (6) < `api` (7) < transporte. Resultado:
**0 pares mutuos entre componentes del corte y 2 ciclos contados**, los de la
base (`models↔runtime`, `links↔store`), igual que `origin/ember/int-stack`.

### Medición de selección (con el cierre transitivo)

La medición de la primera vuelta contaba solo los tests del brick cambiado.
La correcta suma el brick cambiado más todos los bricks que dependen de él
(transitivo, sobre el grafo de `check_layers`, incluidos los bases
`cli`/`mcp`/`resident`/`selfdoc` que los consumen), contra el total recogido
(4229 tests, más 1923 de `test/project` que cruzan bricks y no son de ningún
brick). Conteo por `pytest --collect-only` sobre esta rama (el error de
colección de `test_api_mcp.py` es el extra `mcp` no instalado en el venv de
medición; se recoge en el CI):

| Cambio en | Bricks en la selección (cierre) | Tests que suma | % del total (4229) |
|---|---|---:|---:|
| `stores` (núcleo) | stores, edges, views, anchors, api, cli, mcp, resident, selfdoc | 1338 | 31,6 % |
| `edges` | edges, views, anchors, api, cli, mcp, resident | 745 | 17,6 % |
| `views` | views, anchors, api, cli, mcp, resident | 543 | 12,8 % |
| `anchors` | anchors, api, cli, mcp, resident | 471 | 11,1 % |
| `api` (fachada) | api, cli, mcp, resident | 407 | 9,6 % |
| `ports` (hoja histórica, control) | casi todo el sistema | 1936 | 45,8 % |

Lectura honesta: partir `api` sí selecciona menos que el monolito (un cambio
en `edges` ya no arrastra los 471 tests del núcleo ni los de `views` aguas
abajo... al revés: arrastra 745 contra los 865+ que arrastraba el `api`
entero), pero el cierre transitivo manda: todo termina en los bases
(`cli`/`mcp`/`resident` suman 347 tests y dependen de casi todo) y
`test/project` (1923) no lo selecciona ningún brick. El beneficio real por
componente es el de la tabla; el resto es deuda de los tests cruzados.

### Puertas de esta rama

- `poly check`: verde (13 componentes + 4 bases).
- `check_layers.py`: PASS (14 paquetes, 81 aristas, 0 violaciones, **2 ciclos
  contados**, los de la base).
- `check_axes.py`: PASS (29 ejes, 1276 archivos; contadores de
  `modelos`/`reglas`/`analisis_de_grafo`/`notacion`/`admin_del_store`/
  `paquetes` recalibrados a lo medido).
- `test_clean_code_rules.py` + `test_command_taxonomy.py`: 1513 passed.
- Suite entera (`-n 4`, una corrida): 4189 passed, 41 skipped, 1 xfailed y
  los mismos 3 fallos de la base `int-stack` (2 de `test_check_axes_anillos`
  y 1 de gobernabilidad), verificados idénticos corriendo esos tests en
  `f316c5f21`.
