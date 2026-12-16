# Evaluación: llevar `kimun` como núcleo de `sldb`

Clase de página: decisión (evidencia de `desk/tasks/task-evaluar-llevar-kimun-como-core-de-sldb.md`). Fecha: 2026-11-30.

> **Nota de alcance (JP, 2026-11-30):** Por decisión del dueño, la evaluación medida no usa el store vivo de `deskops` como oráculo único; usa un **corpus sintético reproducible** (`test/project/fixtures/kernel_eval/`) y la suite ejecutable `test/project/eval/test_kimun_core_eval.py` bajo `docs/spec/mecanismos/disciplina-de-tests.md`. No implementa ni migra consumidores todavía.

---

## 1. Estado de partida tras el 2026-11-30

Desde el 2026-11-26 (cuando se abrió la tarea de evaluación) ambos proyectos cerraron hitos decisivos:

- **En `sldb` (`main` `fb2b7800e`):** cerró el refactor Python a 27 módulos y 8 anillos (`docs/spec/mecanismos/cierre-del-refactor.md:3-48`), quedando deliberadamente sin cortar los últimos 70 imports del kernel hacia librerías para no duplicar trabajo si `kimun` pasa a ser el núcleo (`cierre-del-refactor.md:53-58`). La especificación formal de los 9 módulos y `Sistema.lean` compila en Lean (`lake build`), con 3 críticos y 4 altos abiertos en la primera revisión de Etapa 3 (`docs/spec/lean/concilio/etapa-3-codex.md:5-22`).
- **En `kimun` (`main` `ba9dddd3` / código `f18a797b`):** ya implementó los 9 módulos del spec en Ring 0/1 bajo `bb lint`, el módulo **Acción** con hooks y propuestas persistidas, **Proyección/edición** con escritura atómica y merge de 3 vías, **literales tipados XSD 1.1 y `@lang`**, **compilador determinista Clojure → Turtle/TriG + adaptador Python (`rdflib`/`owlrl`/`pyshacl`/`pyoxigraph`)**, y **un único parser de Markdown sobre tree-sitter** (Tarea 9 cerrada el 2026-11-30). Quedan en `draft` 6 tareas del modelo semántico, entre ellas el modelo de documento como clase + forma SHACL (`kimun/desk/tasks/Board.md`).

---

## 2. Tabla módulo por módulo (`docs/spec/modulos/` → `kimun`)

Las rutas de `kimun` parten de `/home/jp/proyectos/kimun/`; las de `sldb` de `/home/jp/proyectos/SLDB_1/sldb/`.

| Módulo del spec (`sldb`) | Qué resuelve `kimun` hoy (archivo:línea) | Qué contradice o difiere | Qué queda en Python (`sldb` / adaptador) |
|---|---|---|---|
| **Puertos** (`docs/spec/modulos/puertos.md:6-42`) | Puertos explícitos en `src/kimun/kernel/ports/core.cljc:8-65` (`Hasher`, `TextNormalizer`, `IdMinter`, `TextSegmenter`, `LazyMaps`), más `datalevin.cljc:1-90`, `treesitter.cljc`, `git.cljc`, `exec.cljc`. | `kimun` no usa LMDB propio de hashes de documentos sino git + Datalevin pod. | Adaptador semántico (`kimun/adapters/semantic/kimun_semantic/server.py`, `ops.py`) y cliente/SDK Python para consumidores (`deskops`, `IR`, `graph_ui`). |
| **Errores y hallazgos** (`docs/spec/modulos/errores-y-hallazgos.md:6-62`) | Contrato de error tipado por `ex-info` con `:type` en `src/kimun/kernel/base/err.cljc:1-28` (`raise`, `rescue`, `rescue-any`). | No implementa todavía la taxonomía de clasificación de hallazgos (`esperado` / `reparable` / `error`) parametrizada por política del store (`errores-y-hallazgos.md:15-20`). | Mapeo de hallazgos de la cara Python y políticas por store de consumidores (p. ej. `deskops` gates). |
| **Grafo** (`docs/spec/modulos/grafo.md:6-58`) | DB inmutable Ring 0 en `src/kimun/kernel/graph/db.cljc:1-90` con proposiciones `(R A B)` en contexto, `:how` (`:declared`, `:observed`, `:proposed`, `:calculated`), `:by`, literales XSD 1.1 (`literal.cljc:1-154`) y canonización (`base/canon.cljc:1-86`, `base/ref.cljc:1-90`). | `kimun.kernel.graph.types/ancestors-of` (`types.cljc:35-60`) aún calcula jerarquía por puntos; pasa a `rdfs:subClassOf` calculado en las tareas del modelo semántico. Falta impedir públicamente anotar `:observed` sin lectura (crítico 1 de `etapa-3-codex.md:7`). | Traductor/fachada de `GraphSnapshot` y modelos Python mientras los consumidores migran. |
| **Árboles** (`docs/spec/modulos/arboles.md:6-44`) | Contrato genérico por lenguaje en `src/kimun/kernel/trees/language.cljc:1-100` (`:id`, `:accepts?`, `:locator`, `:parts`, `:find`, `:states`, `:reads-unaccepted`), desacoplado del kernel; Markdown unificado en tree-sitter (`cst_ast.cljc`, `f18a797b`). | Cumple el desacople por lenguaje; los lectores `ast.parse()` de Python y `argparse`/`click` de `sldb selfdoc` no están portados a `kimun`. | Extractores Python específicos (`selfdoc`, análisis de código Python/TS si no se pasan a declaraciones). |
| **Consulta** (`docs/spec/modulos/consulta.md:6-46`) | Esquema Datomic/Datalevin + motor Datalog puro + `pull` en `src/kimun/kernel/query/datalog.cljc:1-90`. | No devuelve aún el objeto `Alcance` (`todo`/`una parte`/`nada`) explícito en cada respuesta ni parsea el lenguaje textual de `RuleDoc` de `sldb`. | Evaluador actual de predicados `sldb` (`sldb.models.rule_doc`) hasta migrar las reglas o portar su parser. |
| **Anclaje** (`docs/spec/modulos/anclaje.md:9-58`) | `src/kimun/kernel/anchoring/declared.cljc:1-88` (`translate` por lenguaje) y `marks.cljc:1-104` (`field-anchors`, `mark-states`: `:anchored`, `:mutated`, `:ambiguous`, `:missing`, `advance-marks`). | En `kimun` la detección de cambios de archivo descansa en git (`:since`); en `sldb` usa `doc:Modelo:id@sha256:H` calculado sobre `model_dump()` de Pydantic (`src/sldb/models/doc_anchor_value.py:19-56`). | Validadores Pydantic `before` que transforman valores antes del hash de contrato (`WorkItemDoc._normalize_status` en el corpus sintético). |
| **Proyección** (`docs/spec/modulos/proyeccion.md:6-59`) | Escritura atómica con `:expected-hash` y merge de 3 vías (`src/kimun/kernel/projection/write.cljc:1-35`, `merge.cljc:1-90`), `write-file!` en `ops/sdk.cljc:147-165`, más compilador determinista Clojure → Turtle/TriG (`lib/rdf/turtle.cljc:1-90`). | Resuelve escribir fuentes y el conflicto 3-way, pero **todavía falta** la proyección declarativa clase + forma SHACL → plantilla Markdown bidireccional (tarea en `draft` en `kimun`). | Plantillas `⸢rev•…⸥` con marcadores `⸢py•…⸥`, validadores Pydantic de cada consumidor y notaciones (`IR`). |
| **Sostén** (`docs/spec/modulos/sosten.md:6-60`) | `src/kimun/kernel/support/support.cljc:1-90` (`anchor-status`, `compared-rows`, `standing`, `supports`, certeza `:firm`/`:moved`/`:loose` y propagación BFS). | Equivalente en lógica al spec; nombres de estado en inglés (`:firm`, `:moved`, `:loose`) frente al español del spec (`firme`, `movido`, `suelto`) y aún falta cerrar equivalencia ante limpieza de caché (`etapa-3-codex.md:17`). | Ninguna parte crítica queda en Python salvo la exposición en la fachada API. |
| **Acción** (`docs/spec/modulos/accion.md:10-44`) | `src/kimun/kernel/action/hooks.cljc:1-90` (`def-hook`, 4 compuertas, `:manual`, `:before-write`, `:anchor-changed`, `:calculate`, `:reject`, `:observe`, `:propose`) y `contributions.cljc` (log persistente). | `kimun` ya supera al spec mínimo de `accion.md` (que solo cubría `:propose` manual) al añadir `:before-write` `:reject`, `:anchor-changed` y política de aportes `:contribution`. | Reglas `RuleDoc` (`on_write`, `on_transition`, `on_check`) de `sldb` hasta que las declaraciones/SHACL las reemplacen. |
| **Extremo a extremo** (`docs/spec/modulos/extremo-a-extremo.md:23-84`) | Verificado empíricamente sobre el corpus sintético (`test/project/eval/test_kimun_core_eval.py`) para `E2E-1`, `E2E-2`, `E2E-4`, `E2E-5` y `E2E-6` sobre archivos Markdown reales. | Quedan abiertas `E2E-10` (documento con partes) y los 3 críticos formales de `etapa-3-codex.md:5-11` que deben verificarse también sobre `kimun`. | Orquestación de los flujos de alto nivel de `deskops` y `IR` vía cliente Python residente. |

---

## 3. Respuesta a los cinco cruces de `task-evaluar-llevar-kimun-como-core-de-sldb.md`

1. **«kimun ve, sintetiza y genera y no escribe fuentes» vs. el spec que exige editar nodos y aristas:**
   - **Resuelto en `kimun`.** Desde el primer diseño (`diseno-nucleo-sldb.md`), `kimun` incorporó `kimun.kernel.projection.write/save!` (`write.cljc:1-35`), `merge/merge3` (`merge.cljc:1-90`) y `write-file!` / `save-blocks!` en `ops/sdk.cljc:147-165,850-868` con `:expected-hash`, fusión de 3 vías y guarda `:before-write`. Ya no hay contradicción de principio: la fuente se edita con control de concurrencia y el grafo re-lee.
2. **Shards y árbol de hashes de `.sldb/` vs. git + anclas en `kimun`:**
   - **Divergencia intencional a favor de `kimun`.** `sldb` paga ~1 segundo por escritura reconstruyendo shards y el grafo de reglas sobre 5.142 documentos (`cierre-del-refactor.md:83-86`). `kimun` delega el seguimiento a nivel de archivo en git (`ports/git.cljc`) y solo verifica hashes dentro del archivo sobre lo anclado (`anchoring/declared.cljc`, `support/support.cljc`), evitando versionar índices derivados en git.
3. **«El motor es dueño de todo el grafo» vs. motor Datalog:**
   - **Resuelto en `kimun`.** `kimun` integra `huahaiy/datalevin` (`ports/datalevin.cljc:1-90`) con el esquema unificado de `query/datalog.cljc:12-58`, más exportación determinista a Turtle/TriG (`lib/rdf/turtle.cljc`) y adaptador Python de larga vida (`adapters/semantic/kimun_semantic/`).
4. **Consumidores Python contra un proceso residente del motor:**
   - **Brecha abierta (medida como `xfail`).** Hoy `kimun` tiene `mcp`, `serve` HTTP y `repl`, pero no existe todavía un cliente/SDK Python en `sldb` conectado a un proceso residente de `kimun`. En CLI fría (`test/project/eval/test_kimun_core_eval.py`), `kimun declare read` tarda ~510–600 ms por proceso frente a ~670–910 ms de `sldb stores check`; esto confirma la necesidad del proceso residente (daemon/MCP) para evitar cientos de milisegundos por llamada cuando `deskops` o `IR` invocan el motor repetidamente.
5. **Modelos: clase Python (`StructuredNLDoc`) vs. declaración Clojure + SHACL:**
   - **Brecha principal restante.** `StructuredNLDoc` (`src/sldb/models/structured_doc.py:9-90`) combina campos, plantilla `⸢rev•…⸥`, aristas y validadores Pydantic en Python. En `kimun`, la tarea `task-modelo-de-documento-como-proyeccion-de-clase-y-forma-shacl` está aún en `draft`. Además, en `sldb` los validadores `before` de Pydantic alteran el payload antes de calcular el hash de `__contract__` (probado en `WorkItemDoc._normalize_status` con `"  OPEN "` → `"open"`): cualquier migración debe decidir si esos validadores se ejecutan en la frontera Python o se expresan como normalizaciones explícitas.

---

## 4. Resultados medidos sobre el corpus sintético

Ejecución de `PYTHONPATH=src:. python3 -m pytest -v -s tests/eval/test_kimun_core_eval.py` (2026-11-30, contra `kimun` `ba9dddd3` / `f18a797b` y `sldb` `fb2b7800e`):

- **Resultado global:** **8 passed, 4 xfailed (strict=True)** en 14.87 s (`exit 0`).
- **8 pruebas en verde (capacidades ya cubiertas sobre los mismos archivos fuente):**
  1. `test_sldb_synthetic_store_roundtrip_rules_and_edges`: round-trip de `WorkItemDoc` + `SpecTaskDoc`, `stores check`, `rules_check` y detección de referencia colgante `WorkItemDoc:missing-item`.
  2. `test_sldb_detects_external_edit_and_breaks_doc_anchor`: mutación externa en `task-beta.md` detectada como `store/data-mutation` (`damaged=1`) y fallo de `rules/rule-reviewed-active`.
  3. `test_kimun_reads_declarations_literals_and_terms`: `declare read` (4 relaciones, proposiciones, `#lang/es`, `#xsd/date`), `hooks` (2) y `declare terms` sobre `kimun/eval_core.clj`.
  4. `test_kimun_anchoring_e2e_1_and_e2e_2_on_markdown_sections`: editar sección no anclada (`## Extra Notes`) mantiene 0 rotas (`E2E-2`); editar sección anclada (`## Goal`) reporta `:mutated` contra `HEAD` (`E2E-1`).
  5. `test_kimun_projection_write_concurrency_and_conflict_e2e_4_e2e_5`: `write-file!` fusiona ediciones disjuntas por 3-way merge (`merged=true`, `E2E-4`) y rechaza choque en misma línea con `authoring/conflict` sin corromper el archivo (`E2E-5`).
  6. `test_kimun_query_and_action_hooks_e2e_6`: `:before-write` `:reject` bloquea escritura prohibida (`action/rejected`); consulta `q` no muta propuestas; `run-hook` crea propuesta firmada (`hook propose-review-on-open (declared by eval-suite)`).
  7. `test_kimun_rdf_turtle_compilation_is_deterministic`: `export-rdf {:format :trig}` produce salida idéntica byte a byte en dos corridas consecutivas, conservando literales tipados y `@es`.
  8. `test_measure_cli_cold_latency_baseline`: `sldb stores check`: **911.6 ms** (rango 672–912 ms) vs. `kimun declare read`: **599.4 ms** (rango 513–600 ms).
- **4 brechas registradas como `@pytest.mark.xfail(strict=True)`:**
  1. `test_gap_kimun_reads_python_structured_nldoc_models_directly`: falta proyección clase + SHACL ↔ plantilla Markdown.
  2. `test_gap_kimun_reproduces_pydantic_contract_hash`: falta paridad de hash `__contract__` cuando intervienen defaults/validadores Pydantic.
  3. `test_gap_kimun_evaluates_sldb_ruledoc_predicates`: falta parser/evaluador de predicados `RuleDoc` en `kimun`.
  4. `test_gap_python_resident_sdk_client_for_kimun`: falta cliente Python residente contra proceso `kimun`.

---

## 5. Recomendación y criterio de corte

**Recomendación:** **Sí adoptar `kimun` como próximo núcleo de `sldb`**, manteniendo congelado el trabajo estructural del kernel Python en `sldb` (no cortar los 70 imports restantes de `cierre-del-refactor.md`), **pero ejecutar la migración de consumidores en dos etapas**:

1. **Ahora (decisión de dirección):** declarar `kimun` como núcleo objetivo y exigir bajo `disciplina-de-tests.md` que cada capacidad portada promueva su `xfail(strict=True)` en `test/project/eval/test_kimun_core_eval.py`.
2. **Antes de mover `deskops`, `IR` y `graph_ui` (condición de corte):**
   - Cerrar en `kimun` el bloque de vocabularios + OWL RL/SHACL + **modelo de documento como proyección de clase y forma SHACL** (`Board.md`).
   - Implementar el cliente Python residente sobre `sldb.api` (`test/project/eval/test_kimun_core_eval.py` con **12/12 en verde**, 0 `xfail`).
   - Resolver los 3 hallazgos críticos de `docs/spec/lean/concilio/etapa-3-codex.md` sobre el contrato del kernel.

---

## Decisión del dueño (pendiente de JP)

Anotar aquí la respuesta sobre los 4 puntos de `kimun/docs/v2/drafts/diseno-nucleo-sldb.md §7` y la dirección general:

- **Decisión general (pasar `sldb` a núcleo `kimun` en dos etapas):** `[ ] Aprobado / [ ] Ajustar` — Notas:
- **§7.1 Modelos (`StructuredNLDoc` vs. declaración `kimun` + SHACL):**
  - `(a)` Los modelos pasan a declaraciones de `kimun` y la clase Python se genera (con validadores aparte), o `(b)` `kimun` lee las clases Python como fuente inicial.
- **§7.2 Escritura de fuentes:** confirmado que `kimun` ya tiene `write-file!` / `projection.write/save!` con 3-way merge y `:before-write`; ¿la cara Python escribe vía `kimun` o escribe el SDK y `kimun` re-lee?
- **§7.3 Plantillas existentes (`kimun.surface.models` vs. proyección SHACL nueva):** ¿reemplazar por proyección clase + forma SHACL directamente?
- **§7.4 Identificadores `Modelo:nombre` y lenguaje de predicados de `RuleDoc`:** ¿conservar compatibilidad de lectura sobre `Modelo:nombre` y portar el parser de predicados?
