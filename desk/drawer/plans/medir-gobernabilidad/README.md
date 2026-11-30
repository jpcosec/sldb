# Medir la gobernabilidad del código de sldb, de forma determinista y por módulo

Fecha: 2026-11-30. Repo dueño: sldb. Estado: **el reporte existe** (`tools/governability.py`,
sección "El reporte"); la puerta de caras queda como propuesta. Pedido de JP: saber, sin
leer el código a mano, si hay código duplicado y qué partes deberían ser "clase más métodos",
"clase más herencia" o recibir sus dependencias (inyección), y ver qué módulos están mejor que
otros. Lo de abajo es lo medido el 2026-11-30, cómo reproducirlo y el reporte que lo automatiza.

## Reglas para quien siga

- Se mide con herramientas; no se lee el código para opinar. Una afirmación sobre un módulo
  sale de una cifra que otro puede volver a sacar con el comando escrito acá.
- Las herramientas ya están instaladas: `radon`, `lizard`, `cohesion`, `symilar` y `ruff` en
  `/home/jp/anaconda3/bin`, y `jscpd` en `~/.nvm/versions/node/v22.22.2/bin`. Si un comando
  dice "command not found", agregar esas dos carpetas al `PATH` (el bloque de reproducción lo
  hace). Están anotadas en `~/.claude/CLAUDE.md`, sección "Medir la calidad del código".
- `tools/check_axes.py` y `contracts/` los lleva otra sesión (la del refactor a módulos, pane
  herdr `w6G:p1`). Convertir una medición en puerta que falle se le pide a ella; no se edita
  por cuenta propia.
- Todo se corre desde la raíz del repo sldb (`/home/jp/proyectos/SLDB_1/sldb`), y las rutas
  de este documento son relativas a ella. Los archivos temporales van en `mktemp -d` y se
  borran al terminar.
- Vocabulario: **paquete** es el primer directorio bajo `src/sldb/` (`api`, `store`, `cli`…);
  **módulo** es un eje de `contracts/layers.toml` (un conjunto de archivos con una función,
  que puede cruzar paquetes; `python tools/check_axes.py --map` muestra a qué módulo va cada
  archivo). La medición de abajo es por paquete; el reporte por construir, por módulo.
  **Cara** es una interfaz de sldb sobre sus operaciones: la CLI (`src/sldb/cli`), el servidor
  HTTP (`src/sldb/cli/serve`) y el servidor MCP (`src/sldb/mcp`); la regla es que una cara
  llama a `sldb.api` y no hace la operación por su cuenta. Más vocabulario (puerta, deuda,
  herdr, JP) en `estado-2026-11-30.md`.

## Herramientas

| Herramienta | Qué mide | Comando base |
|---|---|---|
| `radon` | complejidad ciclomática por función; índice de mantenibilidad (MI) por archivo | `radon cc -j src/sldb`, `radon mi -j src/sldb` |
| `lizard` | por función: líneas, complejidad, tokens, parámetros | `lizard --csv src/sldb` |
| `cohesion` | cohesión de cada clase (LCOM) | `cohesion -d src/sldb` |
| `jscpd` | duplicación por tokens, Python y JS/TS | `jscpd --min-lines 6 --reporters console src/sldb` |
| `symilar` (pylint) | bloques de líneas repetidos | ver "Duplicación" |
| `ruff` | reglas de diseño: `C901`, `PLR0911`, `PLR0912`, `PLR0913`, `PLR0915` | `ruff check src/sldb --select C901,PLR0913 --statistics` |

Detalle de `lizard --csv`: no trae fila de encabezado. Las columnas son, en orden (índices
desde 0): líneas de código (0), complejidad (1), tokens (2), **parámetros (3)**, largo (4),
ubicación (5), archivo (6), función (7), firma (8), línea de inicio (9), línea de fin (10). El índice 4 es el largo, no los
parámetros: el 2026-11-30 se confundieron una vez.

## Síntoma medible y patrón que sugiere

Ninguna herramienta dice "aquí va herencia". Miden síntomas, y el paso del síntoma al patrón es
una regla conocida (Fowler, refactorings con nombre):

| Síntoma | Patrón | Se mide con |
|---|---|---|
| Lista larga de parámetros (5 o más) | objeto de parámetros, o clase con ese estado | `lizard` (columna 3), `ruff PLR0913` |
| Los mismos 3 o más nombres de parámetro repetidos en varias funciones de un módulo | clase cuyo estado son esos parámetros, y las funciones como métodos | detector D1, por construir (abajo) |
| Cadenas de `if x == "literal"` sobre la misma variable, `isinstance` en cascada, diccionarios de handlers por string | clase base con subclases (polimorfismo) | detector D2, por construir |
| Clase cuyos métodos no comparten atributos | partir la clase | `cohesion` |
| Clase con solo métodos estáticos | funciones de módulo | `ruff`, `pylint R0903` |
| Imports dentro de funciones; abrir el store, leer `os.environ` o configuración global lejos de la entrada | recibir la dependencia como parámetro (inyección) | `tools/check_axes.py` ya cuenta los imports diferidos; el resto, detector D3, por construir |
| Complejidad 10 o más, MI bajo | partir la función o el archivo | `radon cc`, `radon mi` |

## Medición del 2026-11-30 (main en `0d161f13b`; reproducida igual en `92ecbac1c`)

Por paquete de `src/sldb` (primer directorio bajo `src/sldb/`):

| paquete | archivos | funciones | complejidad media | complejidad ≥ 10 | MI mínimo | ≥ 5 parámetros | ≥ 8 parámetros |
|---|---|---|---|---|---|---|---|
| api | 420 | 1630 | 3.37 | 28 | 39.1 | 181 (11 %) | 20 |
| store | 195 | 903 | 2.89 | 9 | 42.9 | 86 (10 %) | 8 |
| cli | 176 | 876 | 2.58 | 6 | 36.2 | 53 (6 %) | 0 |
| core | 65 | 172 | 3.08 | 1 | 34.9 | 19 (11 %) | 0 |
| code | 26 | 131 | 4.03 | 7 | 38.9 | 9 (7 %) | 2 |
| selfdoc | 28 | 126 | 3.36 | 2 | 39.2 | 18 (14 %) | 3 |
| models | 101 | 124 | 3.56 | 0 | 35.7 | 9 (7 %) | 0 |
| mcp | 38 | 115 | 2.64 | 1 | 47.7 | 11 (9 %) | 2 |
| notations | 37 | 69 | 3.38 | 1 | 40.7 | 1 (1 %) | 0 |
| links | 11 | 34 | 3.79 | 1 | 47.7 | 6 (17 %) | 0 |
| runtime | 1 | 15 | 2.53 | 1 | 61.8 | 0 | 0 |
| ports | 1 | 10 | 2.50 | 0 | 66.4 | 1 (10 %) | 0 |

Las columnas de complejidad y MI salen de `radon` (funciones y métodos de `radon cc`). Las de
parámetros, de `lizard`; por eso su total de funciones difiere en unas pocas del de `radon`.

Lectura, sin más evidencia que estas cifras: la complejidad es baja en todo el código y ningún
paquete está en zona roja de mantenibilidad (MI bajo 20). La señal fuerte son las listas de
parámetros, sobre todo en `api` y `store`: funciones que se pasan el mismo estado (store, raíz
del proyecto, índices). Eso apunta a "clase más métodos" y a objetos de parámetros, no a
herencia. Es una hipótesis: la confirma o la descarta el detector D1. Las cadenas de `if` por
tipo (D2) y la obtención de recursos en el fondo (D3) no están medidas.

### Cómo reproducirla

```bash
cd /home/jp/proyectos/SLDB_1/sldb
export PATH="/home/jp/anaconda3/bin:$HOME/.nvm/versions/node/v22.22.2/bin:$PATH"
T=$(mktemp -d)
radon cc -j src/sldb > "$T/cc.json"
radon mi -j src/sldb > "$T/mi.json"
lizard --csv src/sldb > "$T/lz.csv"
python3 - "$T" <<'EOF'
import collections, csv, json, sys
t = sys.argv[1]
def pkg(path):
    parts = path.split("src/sldb/")[1].split("/")
    return parts[0] if len(parts) > 1 else "(raíz)"
rows = collections.defaultdict(lambda: {"files": 0, "funcs": 0, "cc": 0, "cc10": 0, "mi": [], "lz": 0, "p5": 0, "p8": 0})
for path, blocks in json.load(open(f"{t}/cc.json")).items():
    if not isinstance(blocks, list):
        continue
    r = rows[pkg(path)]
    r["files"] += 1
    for b in blocks:
        if b.get("type") in ("function", "method"):
            r["funcs"] += 1; r["cc"] += b["complexity"]; r["cc10"] += b["complexity"] >= 10
for path, v in json.load(open(f"{t}/mi.json")).items():
    if isinstance(v, dict) and "mi" in v:
        rows[pkg(path)]["mi"].append(v["mi"])
for row in csv.reader(open(f"{t}/lz.csv")):
    try:
        params, path = int(row[3]), row[6]
    except (ValueError, IndexError):
        continue
    r = rows[pkg(path)]
    r["lz"] += 1; r["p5"] += params >= 5; r["p8"] += params >= 8
print("paquete archivos funciones(radon) cc_media cc>=10 mi_min funciones(lizard) >=5params(%) >=8params")
for name, r in sorted(rows.items(), key=lambda kv: -kv[1]["funcs"]):
    if r["funcs"]:
        print(name, r["files"], r["funcs"], round(r["cc"] / r["funcs"], 2), r["cc10"],
              round(min(r["mi"]), 1) if r["mi"] else "-", r["lz"],
              f'{r["p5"]}({round(100 * r["p5"] / r["lz"]) if r["lz"] else 0}%)', r["p8"])
EOF
rm -rf "$T"
```

## Duplicación

- **Copia literal** (2026-11-30): `symilar -d 6 -i --ignore-docstrings --ignore-imports
  --ignore-signatures $(find src/sldb -name '*.py')` encuentra 5 bloques de 6 líneas o más,
  39 líneas de 55.754 (0,07 %). Entre ellos: las listas de comandos de `help_texts_core.py` y
  `help_texts_short.py`; el chequeo de claves de frontmatter en
  `api/documents/frontmatter_keys.py` y `api/documents/lossy_overwrite.py`; el paso de rehash
  del índice en `api/documents/payload_save_steps.py` y `api/documents/untrack_document.py`.
  `jscpd --min-lines 6 --reporters console src/sldb` (corrido en la prueba sin contexto,
  main en `92ecbac1c`) da 20 clones en Python, 280 líneas (0,51 %); el mayor,
  `store/io/documents_index.py` contra `store/io/utils.py`, 24 líneas. Ve más que `symilar`
  porque compara tokens y no líneas.
- **Listas de parámetros**: `ruff check src/sldb --select C901,PLR0913 --statistics` da 160
  hallazgos, todos `PLR0913` (más de 5 argumentos); ninguna función pasa el umbral de
  complejidad de `C901`.
- **Reimplementación**: lo que sí hubo en sldb fueron caras (CLI, `serve`, MCP) que rehacían
  una operación que la API ya tenía (`models update`, `docs update`, `stores semantic-map`;
  corregido en `078ea9bee`), y dos generadores de modelos: el de `sldb models create` y el de
  `sldb.api.create_model` (unificados en `cd18133c2`; `git show --stat <sha>` muestra qué
  tocó cada uno). Ningún buscador de
  copias lo ve. Lo detecta una regla de imports: **una cara no importa escrituras del store**.
  Se encontró con este grep, y el mismo grep puede pasar a ser puerta:

  ```bash
  grep -rlE "from sldb\.store[a-z_.]* import [^\n]*(save_|cascade_store_hash|stamp_model_node|rebuild_derived_indexes|rebuild_sections_indexes|rebuild_edges_indexes|save_document_shard|store_lock)" src/sldb/cli src/sldb/mcp
  ```

  El 2026-11-30, después de esos commits, devuelve un solo archivo: `cli/selfdoc_write.py`,
  que al final reconstruye los índices de secciones y de aristas con funciones del store. Es
  el candidato que queda para pasar por `sldb.api` (que hoy tiene `rebuild_edges` y no una
  reconstrucción de secciones).
  **Decisión de la sesión dueña de `tools/check_axes.py` (`w6G:p1`), 2026-11-30**: la puerta
  queda escrita acá como propuesta, con `cli/selfdoc_write.py` como único caso, y no se
  agrega ahora. JP reordenó el trabajo (invariantes en Lean desde el spec, evaluar el core en
  kimun, definir el plugin, refactorizar, CLI); la puerta entra en el paso de refactorizar, y
  ahí `selfdoc_write.py` pasa primero por `sldb.api` en vez de quedar como deuda.
- **Mismo comportamiento con código distinto**: no tiene detector determinista. Solo
  heurísticas (embeddings, revisión de un agente), que no sirven de puerta.
- `tests/test_command_taxonomy.py` cubre otra parte: cada nombre de cada cara aparece en una
  sola operación de `docs/architecture/command-taxonomy.md`, y la columna de marcas dice dónde
  hay dos nombres para lo mismo (`dup`).

## Lo que falta construir: tres detectores de AST

Cada uno recorre `src/sldb` con `ast` y agrupa por módulo de `contracts/layers.toml` (el eje
al que pertenece cada archivo; `python tools/check_axes.py --map` lo imprime). Las definiciones
son deterministas: la misma entrada da la misma salida.

- **D1, parámetros repetidos**: por módulo, para cada conjunto de 3 o más nombres de parámetro
  (sin `self` ni `cls`) que aparece completo en 3 o más funciones, informar el conjunto, las
  funciones y cuántas son. Es el candidato a "clase más métodos" o a objeto de parámetros.
- **D2, despacho por tipo**: informar (a) las cadenas `if`/`elif` de 3 o más ramas que
  comparan la misma expresión con literales distintos; (b) las cadenas de 3 o más
  `isinstance` sobre la misma variable; (c) los diccionarios literales de 3 o más entradas con
  clave string y valor función, lambda o clase. Son los candidatos a polimorfismo.
- **D3, recursos en el fondo**: informar las llamadas a `open_store`, `get_store_context`,
  `load_store_index`, `os.environ`, `get_config` y `Path.cwd` dentro de funciones que no son
  entrada de una cara (`cli/commands`, `cli/serve`, `mcp/*/tools.py`), junto con los imports
  dentro de funciones. Son los candidatos a recibir la dependencia como parámetro.

La salida es un reporte por módulo: las columnas de la tabla de arriba más D1, D2, D3 y la
cohesión de clases (`cohesion`). Convertirlo en puerta con deuda que solo baja, como la de
anillos, es una decisión de la sesión dueña de `tools/check_axes.py`.

## El reporte: `tools/governability.py`

Construido el 2026-11-30. Solo lectura; usa `radon`, `lizard` y `cohesion` como librerías y
toma el mapa de ejes de `tools/check_axes.py` (`load()` y `owner_map()`) sin modificarlo. Por
acuerdo con `w6G:p1` queda aparte y no como modo de `check_axes.py`.

```bash
python tools/governability.py                     # tabla por eje (módulo)
python tools/governability.py --by package        # tabla por paquete: reproduce la de arriba
python tools/governability.py --findings D1 --module documentos   # D1, D2, D3 o cohesion
python tools/governability.py --json              # todo, con cada hallazgo
```

Cómo leerlo:

- `--by package` da las mismas cifras de funciones, complejidad, MI y parámetros que la
  tabla de 2026-11-30. La columna de archivos cuenta todos los `.py`; la tabla de arriba
  contaba solo los que tienen alguna función o clase, por eso da más.
- Un grupo entre paréntesis no es un eje: `(cli)` es la cara CLI, que `contracts/layers.toml`
  deja fuera del mapa, y los demás son `__init__.py` sin dueño.
- `clases` cuenta las que tienen 2 métodos o más y al menos un atributo; `coh<50`, las de
  ellas con cohesión (`cohesion`) menor que 50 %.
- D1 informa conjuntos **cerrados**: cada uno es la intersección de todas las funciones que lo
  contienen, así que no aparece cada subconjunto de un mismo grupo. Los conjuntos de un eje se
  solapan; `--findings D1` los ordena por funciones por parámetros.
- D2 suma también los `match` con 3 o más casos literales. Un valor de diccionario cuenta
  como callable si es lambda, una función o clase definida o importada en el archivo (un
  nombre importado en MAYÚSCULAS se toma como constante), o un atributo que no está en
  MAYÚSCULAS.
- D3 separa recursos (`D3_rec`) de imports dentro de funciones (`D3_imp`). Las operaciones de
  `sldb.api` que abren el store aparecen en `D3_rec`: son la entrada de la librería y el
  reporte no las distingue; leerlas junto con D1 (si el mismo `store_path` viaja por todo el
  eje, el candidato es un objeto que reciba el store abierto).
- Tests con entradas fijas: `tests/test_governability_report.py` y
  `tests/fixtures/governability/`.
- Los módulos de referencia del kernel van a ser los de `docs/spec/modulos/<modulo>.md` (con
  su contrato en `docs/spec/lean/SldbSpec/Modulos/`); mientras tanto el reporte agrupa por los
  ejes de `contracts/layers.toml`.

## Pendiente

Ver `estado-2026-11-30.md` en esta misma carpeta: el estado del refactor que dejó esta
sesión y lo que quedó abierto.
