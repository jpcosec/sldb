# Qué es un plugin de sldb (aprobado por JP el 2026-12-15)
Estado: aprobado; se implementa por tareas. Base en `origin/main` limpio: sldb `3bad011f5`, deskops `71f4cdd1b`, specIR `29b7d67d`; kimun docs/v2/18 §0 y 19-polylith.md, en el repo de kimun (solo lectura).

## 0. Esqueleto: Django apps, adaptado
Un plugin es una **app** al estilo Django, no un paquete Polylith de sldb: aporta modelos y datos versionados, dependencias entre apps, comandos y datos iniciales.

| Django | Plugin de sldb |
|---|---|
| app en `INSTALLED_APPS` | distribución con entry point sldb.plugins; presencia registrada en SQLite (§4) |
| `models.py` | clases de documento (`module:Clase`, pydantic) registradas por nombre |
| `migrations/` con dependencias | en v0 no: un `MIGRATE.md` que sigue un agente (§4); migraciones automáticas a futuro |
| `management/commands/` | comandos del plugin: CLI propio o verbos de `sldb` (§6) |
| fixtures | semillas (`document`/`text`/`file`) de la declaración (§1) |
| `AppConfig` | manifiesto del plugin (§1–2) |

Hoy el contrato a medias ya existe: `PackageDeclaration` declara modelos, predicados, carpetas, semillas y notaciones (`components/sldb/stores/packages/package_declaration.py:37-47`), `sldb stores install-package` lo fusiona en `.sldb/store.yaml` y construye el store (`components/sldb/stores/packages/install_package.py:34-61`), y se descubren paquetes por el entry point sldb.plugins (`components/sldb/stores/packages/discovery.py:1-21`). Esta spec reemplaza “declaración que se fusiona” por “manifiesto + migraciones”.

## 1. Qué aporta: un manifiesto de datos, único y completo
**Decisión** [Django `AppConfig` + manifiesto VS Code `contributes`]: el plugin aporta **un solo manifiesto declarativo** (`plugin.yaml` en su repo; el mismo contenido como dict tras el entry point) y nada más entra a un store salvo por él. Claves cerradas (`extra="forbid"` ya vive en `package_declaration.py:40`):
```yaml
name: deskops                        # identidad (§2)
version: 0.2.0
engines: {sldb: ">=0.1.16,<0.2.0"}    # compatibilidad (§2)
depends: [{name: sldb-core, version: "…"}]  # (§3)
models: ["deskops.core.models:TaskDoc", …]  # refs module:Clase (clases Python, §5)
relation_types: {owns: {axis: possessive, description: "…"}}  # = predicates de hoy
rules: ["desk/lifecycle/rule-closeout-task-code.md"]          # RuleDoc semilla
views: ["views/board.md"]                                     # ViewDoc semilla
notations: ["pkg:specir/catalogo.yml"]                        # tras registrar modelos
folders: ["desk/tasks", …]
seeds: [{path: "…", mode: managed|if_missing, document|text|file: …}]
commands: [{name: deskops, entry: "deskops.surfaces.cli.thin:main"}]  # (§6)
mcp_tools: {extension: "deskops.surfaces.mcp_extension:register"}     # (§6)
operations: "deskops.operations:OPERATIONS"                         # declaración semántica de la que salen CLI, API y MCP (§6)
```
**Motivo:** VS Code separa lo que una extensión *contribuye* (datos inspeccionables) de su código; eso permite instalar, auditar y migrar sin ejecutar al plugin. Los modelos siguen siendo refs a clases porque un modelo de sldb *es* una clase (§5); todo lo demás es dato, como ya viajan reglas y pantallas como documentos semilla (`docs/architecture/packages.md:26-31`). Si no está en el manifiesto, no existe para el store.

## 2. Identidad, versión y compatibilidad
**Decisión** [VS Code `engines` + rangos OSGi]: `name` es slug único (el del entry point), `version` es semver propio, y `engines.sldb` es un **rango** PEP 440 verificado antes de tocar el store. Mientras sldb sea `0.x`, el rango sube de minor en minor (`>=0.1.16,<0.2.0`); la dependencia pip espeja ese rango.
**Motivo:** hoy specIR y deskops piden `structuredLanguageDB>=0.1.16` sin techo (`specir/pyproject.toml:7`, `deskops/pyproject.toml:10`): cualquier sldb futuro entra en silencio. Un techo convierte “funciona por accidente” en rechazo explícito al instalar.

## 3. Dependencias entre plugins y orden
**Decisión** [dependencias entre migraciones de apps en Django]: cada manifiesto declara `depends: [{name, version}]`; `install-package` resuelve el grafo, rechaza faltantes/incompatibles, y instala en **orden topológico**. Una versión por nombre en un store.
**Motivo:** un desk depende de deskops igual que una migración depende de la de otra app: sin orden, correría antes que los modelos de deskops. Hoy la dependencia es implícita: specIR siembra `deskops.models:MaterializationContractDoc` (`specir/src/specir/install.py:71`) sin declarar que necesita a deskops antes.

## 4. Cambios de esquema en v0: los hace un agente, no un mecanismo
**Decisión (JP, 2026-12-15):** v0 es para estabilizar. No hay mecanismo de migraciones todavía: cuando un plugin cambia sus modelos, carpetas o semillas, el cambio en los stores que lo usan lo hace un agente siguiendo el `MIGRATE.md` del plugin (qué cambió, en qué versión, qué hacer en un store existente, cómo comprobar que quedó), como hoy hace deskops. Las migraciones versionadas al estilo Django/alembic (registro por plugin en SQLite, `migrate.sh`, solo aditivas) quedan como feature futura; el diseño de arriba se conserva en la historia de este archivo para cuando toque.

## 5. Código: datos + clases de modelo; cero hooks nuevos en v1
**Decisión** [microkernel de Richards: puntos cerrados; pluggy solo como forma futura]: sldb ejecuta del plugin solo (a) **importar las clases de modelo** declaradas —imprescindible para validar/renderizar, y ya ocurre al instalar— y (b) cargar `mcp_extension.register(server, context)` al servir MCP (§6). **No hay hooks genéricos estilo pluggy en v1**; si un ciclo los exige, se agregan con nombre cerrado en una `hookspec` y ese es todo el cambio.
**Motivo (lo que deskops necesita):** ya declara como **datos** lo que sldb debe ejecutar: transiciones con efectos y ganchos `argv` sin shell en el `RelationDoc` (`deskops/core/lifecycle.py:85-96`), ejecutados por su propio `HookRunner` (`deskops/core/effects.py:93-100`); gates de activación/closeout como `RuleDoc on_transition` que sldb evalúa (`deskops/data/desk_declaration.yaml:21-34`). Lo demás —evidencia git real (`deskops/core/closeout_gates.py:1-8`), subprocesos— es código de deskops en su proceso. Pluggy ahora sería superficie sin consumidor.

## 6. Superficies: semánticas, y generadas sin declarar nada a mano
**Decisión (JP, 2026-12-15):** las superficies de un plugin (CLI, API, MCP y, si la tiene, su UI) son una **abstracción semántica sobre sldb**: el agente dice "agrega una tarea", "cierra la tarea X", nunca "crea un documento del modelo TaskDoc". sldb queda debajo.

**Hoy en deskops** se declara tres veces a mano: el CLI en argparse, las herramientas MCP en `surfaces/mcp_extension.py` y una tabla `MCP_SURFACE` (`surfaces/mcp_surface.py`) que dice qué comando va con qué herramienta, más un test que impide que se separen. Eso es lo que hay que eliminar.

**Propuesta: la interfaz del brick es la declaración.** En Polylith cada componente ya publica su `interface.py`. El plugin tiene un brick `operations` cuya interfaz son funciones de dominio con tipos y docstring (`add_task(title: str, kind: TaskKind) -> Task`, `close_task(task_id: str, reason: str)`); esa lista de funciones públicas **es** la API, y no se escribe en ningún otro lado. Cada superficie es una base de ~20 líneas que recorre la interfaz y la monta:
- **API (Python):** la interfaz misma; la UI propia de un plugin la usa por HTTP (abajo).
- **MCP:** FastMCP (ya en uso, v4) registra cada función como herramienta leyendo firma y docstring: `for fn in interface.__all__: mcp.tool(fn)`. El mismo servidor sirve por stdio y por HTTP (streamable HTTP), así que la UI y el agente usan lo mismo: el MCP va encima de la API.
- **CLI:** `cyclopts` (liviano, arma subcomandos desde funciones con tipos y docstring, entiende pydantic) sobre las mismas funciones; o `fastmcp generate-cli` sobre el servidor, que deskops ya probó (t224). Recomiendo cyclopts: no necesita levantar el MCP para correr un comando.
- **Ayuda y documentación:** salen del docstring de cada función (cyclopts y FastMCP ya los leen).
- **Linteo:** `poly check` asegura que las bases usen solo la interfaz; un chequeo propio rechaza en la interfaz funciones sin docstring y parámetros o nombres genéricos de sldb (`model`, `document`, `doc_id`, `payload`, `create_document`, `apply_batch` y los demás verbos de `sldb.api` que escriben documentos). Ese chequeo es `sldb plugins lint <módulo>` en la CLI y `sldb.api.lint_plugin_interface(<módulo>)` en la API: recorre por AST, sin importar el módulo del plugin, cada función pública de `__all__` (o toda función pública si la interfaz no declara `__all__`), sale con código 1 nombrando cada falla y 0 si está limpia. `<módulo>` es la ruta al archivo de la interfaz, su carpeta o el nombre punteado del módulo.

Lo que se escribe a mano es solo la función de dominio; CLI, MCP, HTTP y ayuda salen solos.

**Probado (spike t266, 2026-12-15, mini-plugin sintético en robocop2, 7 tests pasan):** la base MCP mide 27 líneas y la del CLI 20, ambas un bucle sobre `interface.__all__`. Agregar una quinta función a la interfaz la hizo aparecer sola en el CLI, en el MCP por stdio y por HTTP, sin tocar las bases (el test lo comprueba por hash). La ayuda del CLI y la descripción de la herramienta MCP salen del docstring. El linteo (46 líneas, por AST) rechaza una función sin docstring o con `create_document`/`payload`. Tiempos: CLI cyclopts `--help` 0,3 s y un comando 0,4 s sin servidor; `fastmcp generate-cli` genera 265 líneas, exige levantar el servidor y tarda 1,4 s en `--help` y 2,9 s por comando, y pierde las opciones de los Enums: queda descartado para el CLI humano. Detalles a resolver al adoptarlo: cyclopts imprime el repr de pydantic (hace falta un render), y los nombres difieren entre superficies (`add_task` en MCP, `add-task` en CLI).

- deskops conserva su CLI (`deskops …`) por esto mismo: es su vocabulario. De `sldb` solo cuelgan los verbos genéricos que sirven para cualquier plugin (`stores install-package`, `stores doctor`).
- `graph_ui` no es plugin: es una cara en su repo que entra solo por `sldb.api`.

## 7. Anillos: el plugin queda fuera; chequeos al instalar
**Decisión** [kimun 18 §0, adaptada]: un plugin **no tiene anillo** (`k0..k5`/`lib`/`faces` en `contracts/layers.toml` son estructura interna de sldb): queda **por encima de las caras**, como consumidor, y solo importa `sldb.api` (y `sldb.api.mcp`). Al instalar se chequea: manifiesto cerrado y válido, `engines.sldb` (§2), grafo de dependencias (§3), las superficies semánticas (§6) y que los modelos importen solo desde `sldb.api`. Hoy instalar es fusionar y construir (`install_package.py:34-61`), sin esa puerta.
**Motivo:** de kimun 18 §0 tomo “solo depende hacia adentro; lo hace cumplir `pkg check`” traducido a la única frontera de sldb (`sldb.api`); **no** tomo declarar `:ring` por paquete ni montar paquetes en proceso (kimun 19 describe *su* repo). JP dijo que `:ring` + `pkg check` no bastan porque no dicen nada de versiones, dependencias ni migraciones —donde un plugin rompe un store.

## 8. Ejemplos
### 8a. specIR (ya es plugin; qué le falta)
Hoy: entry point `specir` (`specir/pyproject.toml:38-39`); `PLUGIN` lleva declaración + MCP con wrapper perezoso para no cargar el extra MCP al instalar (`specir/src/specir/plugin.py:9-10,30`); la declaración se *construye en código* desde `data/*.yaml` —modelos de dominio + de sldb + `MaterializationContractDoc` de deskops— y siembra relaciones, reglas, vistas, las doce notaciones y la composición del catálogo (`specir/src/specir/install.py:88-204`).
Le falta: (1) manifiesto de datos —un callable regenera las semillas en cada instalación—; (2) `engines.sldb` con techo (solo `>=0.1.16`, `pyproject.toml:7`); (3) `depends` declarada (deskops va implícito, `install.py:71`); (4) una declaración semántica de operaciones de la que salgan su CLI y su MCP (§6).

### 8b. deskops (dato / código / superficie)
Ya es plugin a medias: entry point `deskops` (`deskops/pyproject.toml:18-19`) con `PLUGIN` solo-declaración —modelos `MODEL_REFS` + `ViewDoc` y semillas de vistas— (`deskops/core/models/registry.py:61-80`), sin `mcp_extension` en `PLUGIN` aunque existe `register` (`deskops/surfaces/mcp_extension.py:71`).
- **Dato:** modelos de `deskops/core/models/` (`registry.py:23-29`), vistas de `data/views/`, declaración de desk (`deskops/data/desk_declaration.yaml:44-58`): carpetas `desk/*`, grafo de ciclo de vida (`data/lifecycle/`, 20 RelationDoc) y reglas (`data/rules/`; gates en líneas 21–34 del YAML).
- **Código** (procesos de deskops, §5): `closeout_gates` (evidencia git), `lifecycle`/`lifecycle_hooks`, efectos inyectados `ProcessRunner`/`GitRefChecker`/`HookRunner` (`deskops/core/effects.py:33-100`), materializadores y operaciones.
- **Superficie:** CLI propio `deskops` (thin client, `thin.py:1-8`) —se conserva (§6)— y MCP por extensión (falta cablearla en `PLUGIN`).
En v0, el cambio de cada store que ya usa deskops lo hace un agente siguiendo `deskops/MIGRATE.md` (§4).

## 9. Decidido y lo que queda
- Verdad: en v0 la declaración vive en SQLite; los cambios de esquema los hace un agente con el `MIGRATE.md` del plugin (§4). Migraciones automáticas: futuro.
- CLI de deskops: se conserva, como superficie semántica (§6).
- Compatibilidad de versiones (§2): decidido por mí, no es pregunta — en v0 cada plugin fija la versión de sldb con la que se probó (`>=0.1.x,<0.2.0`) y se sube a mano cuando su suite pasa contra la nueva.
- Sin preguntas abiertas para JP en este borrador.
