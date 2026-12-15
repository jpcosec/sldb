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
