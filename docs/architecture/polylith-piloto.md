# Piloto Polylith en sldb: ports como componente, cli como base

Piloto (tema loose, namespace `sldb`): `sldb.ports` es ahora un componente en
`components/sldb/ports` y `sldb.cli` una base en `bases/sldb/cli`. El resto de
`sldb` sigue en `src/sldb`. Ningún import cambió: `sldb.ports…` y `sldb.cli…`
se importan igual. La configuración vive en `workspace.toml` y el empaquetado
usa hatchling + `hatch-polylith-bricks`, con los bricks declarados en
`[tool.polylith.bricks]` de `pyproject.toml`.

## Qué hizo falta para que la mezcla funcionara

La mezcla bricks + `src/sldb` **no** funciona tal cual, y conviene que quede
escrito por qué:

- `src/sldb/__init__.py` es un paquete regular (tiene `__init__.py` con los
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
`tests/test_clean_code_rules.py` ahora barre también `components/` y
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

1. **`poly check` pasa pero no ve `src/sldb`.** Solo conoce bricks: `ports` y
   `cli`. Todo el resto del paquete no es un brick, así que los imports de
   `cli` hacia `sldb.api`, `sldb.store`, etc. no se contrastan contra nada.
   Es un verde parcial: valida los dos bricks y su grafo entre ellos, no el
   sistema.
2. **`poly test diff` no es el selector de tests para un cambio de fuente.**
   Reacciona a cambios en los *tests*: tras tocar solo código de `ports`
   reporta 0 afectados (estrategias `imports` y `path`). El selector que sí
   responde a la fuente es `poly diff --bricks` (`ports`, 0,44 s). El flujo
   útil hoy es: `poly diff --bricks` → correr los tests del brick
   (`tests/ports`: 1,8 s contra 795 s de la suite entera, ~440×).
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
| `pytest -q -n 4` (suite entera, esta rama) | 4126 passed, 17 failed, 41 skipped, 1 xfailed en la primera corrida; tras corregir 3 rutas de tests que leían `tests/...` (catálogo de `spec_catalog_sync`, fixtures de gobernabilidad y el `pythonpath` del proceso externo de `test_serve_cache_externo`), las áreas afectadas re-corren en verde y quedan 4140 passed con solo los 3 fallos preexistentes de `origin/main` | 763 s |
| `pytest -q -n 4` (`origin/main`, worktree limpio) | 4140 passed, 3 failed, 41 skipped, 1 xfailed | 893 s |
| `tools/check_layers.py` y `tools/check_axes.py` | salida idéntica a `origin/main` (diff vacío, incluidos los 2 ciclos contados y las notas de deuda) | — |
| `bash tools/check.sh --fast` | mismas puertas en fallo en ambas ramas (`núcleo aislado identidad anillos tamaño`, preexistentes); la única diferencia en la salida son los prefijos de ruta en los tracebacks (`components/sldb/...` en vez de `src/sldb/...`). `check_identity.py` se adaptó a las tres raíces para que su salida también sea idéntica | — |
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
`src/sldb/`**, reducido a `__init__.py` y `__main__.py`, y el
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
  (`from sldb import StructuredNLDoc`, `SLDBRenderer`, …; 251 usos
  entre tests y código) y hace funcionar `python -m sldb`. Sin
  `__init__.py` no hay dónde ponerlos: un namespace package no
  ejecuta código.
- En el wheel no hay problema (una sola raíz): el `__init__.py`
  viaja en `src/sldb` y todo funciona, como se midió arriba. El
  problema es solo el checkout editable, donde las porciones viven
  en raíces distintas.

Opciones para cerrarlo, a decisión de JP (no se inventó un rodeo
fuera de la herramienta):

1. **Aceptar el parche** (estado actual): `src/sldb/__init__.py`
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
| `sldb.rules` | `api/rules` | 43 |
| `sldb.tags` | `api/tags`, `api/semantic` → `sldb.tags.semantic`, `api/matching` → `sldb.tags.matching` | 60 |
| `sldb.anchors` | `api/anchors`, `api/code` → `sldb.anchors.code`, `api/segments` → `sldb.anchors.segments` | 64 |
| `sldb.views` | `api/views`, `api/notations` → `sldb.views.notations` (el brick previo `sldb.notations` no cambia) | 72 |
| `sldb.schema` | `api/schema`, `api/model_create`, `api/model_drafts`, `api/model_registry` como submódulos | 69 |
| `sldb.stores` | `api/stores`, `api/packages` → `sldb.stores.packages`, `api/corpus` → `sldb.stores.corpus` | 106 |
| `sldb.edges` | `api/edges`, `api/graph` → `sldb.edges.graph` | 202 |
| `sldb.documents` | `api/documents`, `api/records` → `sldb.documents.records` | 193 |

En `sldb.api` quedan la fachada y ocho archivos sueltos (`actor` no:
bajó a `sldb.documents.actor` porque importarlo ejecutaba la fachada
entera desde los documentos; quedan `change_translation`,
`changes_ops`, `kimun_bridge`, `kimun_lock`, `mcp`, `search` y
`where`), que cruzan varios componentes y no son de un solo dominio.

### Ciclos entre componentes: lo que no se pudo separar del todo

Los ocho paquetes nuevos comparten la capa 3 (`operaciones`) en
`contracts/layers.toml`, con `api`: el grafo entre ellos es cíclico y
la puerta lo cuenta (295 ciclos contados, 0 violaciones), igual que
ya contaba los ciclos dentro del antiguo `api`. Separarlos en capas
distintas exigiría rediseñar las dependencias, no mover archivos; no
se inventó ningún rodeo. Lo que sí quedó verificado: los 547 módulos
de los bricks nuevos importan solos en un proceso fresco (antes
fallaban en tres cadenas concretas, cortadas en su arista difiriendo
un import: `documents.payload_save` → `on_write_gate`/
`transaction_state`, `rules.rules_on_check` → `anchors`, y
`views.notations` → `sldb.api.where`).

Dos ajustes de contrato que el corte exigió, distintos de mover
rutas: los ejes `semantica` y `modelos` declaraban carpetas comodín
(`api/tags`, `api/schema`) que al anidar submódulos pasarían a
reclamarlos dos veces; ahora declaran los archivos raíz explícitos.
Y los hooks de apertura (`index_build`, barrido de stale) se
registraban solo al importar la fachada: ahora los registra el
propio `open_store` al cargarse, o un proceso que entra por un brick
abriría stores sin barrer (lo cazó `test_live_stale_security`).

### Medición de selección antes y después

| | Antes | Después |
|---|---|---|
| Brick que selecciona un cambio en código de reglas | `api` (865 tests recogidos en `test/components/sldb/api`) | `rules` (43 tests en `test/components/sldb/rules`) |
| `poly diff --since HEAD --bricks --short` tras tocar un archivo hoja de reglas | `api` | `rules` (0,5 s) |
| Tests del brick `api` | 865 | 58 (fachada y superficie) |

### Puertas de esta rama

- `poly check`: verde en cada paso y al final (21 bricks).
- `check_layers.py`: PASS (18 paquetes, 138 aristas, 0 violaciones,
  295 ciclos contados en la misma capa).
- `check_axes.py`: PASS (29 ejes, 1272 archivos, 0 violaciones; las
  unidades `relaciones`, `mcp`, `anclaje`, `semantica`, `documentos`
  y `residente` recalibraron sus contadores a mano, como pide la
  puerta).
- `check_identity.py`: las mismas 14 violaciones preexistentes de la
  base (los ocho paquetes nuevos entraron en `[product]`).
- Suite entera (`-n 4`): 4049 passed, 174 skipped, 1 xfailed y los
  mismos 3 fallos conocidos de la base (2 de
  `test_check_axes_anillos` y 1 de governability).
