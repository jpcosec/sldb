# Fichas: propuestas, specs viejos y borradores (autoridad 5)

Pasos 1 y 2 de `../metodologia.md`, para el grupo de fuentes de orden 5: `propuesta/`, los `.md` y `*.spec.yaml` del nivel superior de `docs/`, `docs/surface/`, `docs/requests/`, `docs/opsys/`, `docs/ui-workbench/` y `desk/drawer/plans/*/`. No se leyó `docs/architecture/`, `docs/spec/`, `docs/atoms/` ni `desk/atoms/`. Extractor: agente. Fecha de extracción: 2026-11-27. Esta página no concluye cuáles son los principios: solo inventaría y cita.

Convenciones. Las rutas son relativas a la raíz del repo `sldb/`. Cuando un documento no lleva fecha, se usa la del último commit (`git log -1 --format=%ad --date=short`), y se dice. Todos los documentos de `propuesta/` salen con 2026-10-03 porque entraron juntos en ese commit; ninguno lleva fecha propia. «Quién lo escribió» es lo que dice el documento, no lo que se infiere por el estilo.

## Inventario

Estado: vigente (lo dice o otro documento vigente se apoya en él), reemplazado (él mismo u otro dice que lo reemplazaron), borrador, sin verificar (nada dice si sigue valiendo).

| ruta | fecha | quién lo escribió | estado | señales |
|---|---|---|---|---|
| `propuesta/README.md` | 2026-10-03 (git) | agente, primera persona («mi primera clasificación»), sin firma; se dirige a JP | sin verificar | Cifras fechadas en el momento (1.208 pruebas, 53 símbolos, 54 afirmaciones falsas en `docs/`). Dice que `selfdoc check` está «en rojo (preexistente)». Dice «Lo que queda abierto: Una decisión» (la superficie autorada) pero `09` ya la declara como la única abierta y `07` la numera 10: coherente entre sí, no verificado contra hoy |
| `propuesta/00-DIAGNOSTICO.md` | 2026-10-03 (git) | agente, síntesis de «cuatro agentes sin contexto previo» (l.3) | sin verificar | Cifras de 586 archivos, 103 módulos, 1.207 pruebas, todas de septiembre-octubre. Cita `src/nldb/` y `sldb ontology` y marca con `<!-- gone -->` (l.134-137) que ya no existen. El marco de siete funciones (S1-S5, S3*, A) es el de un modelo de sistemas viables que el propio agente trae; no es vocabulario de sldb |
| `propuesta/01-PROPUESTA.md` | 2026-10-03 (git) | agente, primera persona | reemplazado | `07` (l.218-251: «Actualizado tras cerrar las dudas») y `09` (l.299-310 de ese archivo: «Lo que esto cambia en el plan») reordenan y agregan fases; el estado de la tabla final (l.325-336) es de octubre. La Fase 5 queda corregida por `02` y esta por `03`. Reemplazo parcial: lo que no se corrigió sigue sin verificar |
| `propuesta/02-QUE-ES-ESTE-REPO.md` | 2026-10-03 (git) | agente, primera persona | reemplazado | `03` (l.1-5 y l.160-163) lo corrige: «La identidad que declaré en `02` dice ... Eso describe **una** de sus superficies». `contracts/identity.toml` adopta la frase de `03`, no la de `02` |
| `propuesta/03-QUE-ES-REALMENTE.md` | 2026-10-03 (git) | agente, primera persona | vigente | `contracts/identity.toml` (l.10-17) repite casi literal la frase corregida (l.163 de `03`); `desk/drawer/plans/spec-de-producto-de-sldb/README.md:44-47` la cita como lo que «el repo ya declara». Cifras (1.551 documentos, 1.368 no Markdown) fechadas en octubre |
| `propuesta/04-LOS-EJES.md` | 2026-10-03 (git) | agente, primera persona | sin verificar | Dice 24 ejes y 425 archivos; `contracts/layers.toml` tiene hoy 32 ejes (32 campos `does`). Dice «De los diez ejes» (l.259) en un documento que ya describe 24: texto de la versión 1 sin actualizar. El eje «bitácora» (l.80) describe el journal, retirado el 2026-11-04 (`docs/versionado-y-colaboracion.md:35-40`). Clasifica `enlaces` como accesorio (l.288) y `07` lo revisa como «capacidad sin superficie» (l.304) |
| `propuesta/05-EL-DAG.md` | 2026-10-03 (git) | agente, primera persona; responde a un pedido («Pediste el dibujo») | sin verificar | Dibujo de niveles con cifras (1.787 ciclos entre ejes, 61 archivos en el nudo del núcleo) de octubre. Los nudos y pesos de aristas no se recalcularon |
| `propuesta/06-NIVELES-NO-SON-UNIDADES.md` | 2026-10-03 (git) | agente, primera persona; responde a una pregunta de JP («La conclusión que propones») | sin verificar | `09` (duda 2, l.81-83 de ese archivo) corrige su afirmación de que el núcleo es «indivisible». Dice que `tests/core/` no existe; no se comprobó hoy. Se declara a sí mismo «lo que sigue sin verificar» (l.237-244) |
| `propuesta/07-LO-QUE-FALTA.md` | 2026-10-03 (git) | agente, primera persona; se dirige a JP («una **es decisión tuya**», l.248) | sin verificar | Inventario de 11-12 puntos de octubre. Cuenta «cuatro proyectos ... dependen de `sldb`» (kgdb, spec2viz, hum-scrapper, ontology, deskops); el repo `kgdb` ya no existe en el workspace. Se contradice en parte con `09` (ver Contradicciones) |
| `propuesta/08-LA-SUPERFICIE.md` | 2026-10-03 (git) | agente, primera persona («Tenías razón en las dos cosas») | sin verificar | 53 símbolos medidos en octubre sobre cinco consumidores; `spec2viz` está retirado (ver `AGENTS.md` del workspace) y `kgdb` no está |
| `propuesta/09-DUDAS-CERRADAS.md` | 2026-10-03 (git) | agente, primera persona | sin verificar | Cada duda cerrada con una medición de octubre. La duda 5 (falta `layout_version`) sigue cierta: `grep -rn layout_version src/sldb` no devuelve nada. La duda 7 (`click_scanner` sin uso, `click` no declarado) no se recomprobó |
| `propuesta/BUNDLE.md` | 2026-10-03 (git) | agente (prompt para los diagnosticadores) | sin verificar | Es el contexto que se les dio a los cuatro agentes. Describe sldb como «Una biblioteca que convierte documentos de texto estructurado en objetos validados» (l.11-12), la identidad que `03` corrigió |
| `propuesta/diag-s1-s2.md` | 2026-10-03 (git) | agente diagnosticador, sin contexto previo | sin verificar | `propuesta/README.md:21-22`: «No los edité: están como los entregaron, incluidos sus errores» |
| `propuesta/diag-s3-s3s.md` | 2026-10-03 (git) | ídem | sin verificar | ídem |
| `propuesta/diag-s4-s5.md` | 2026-10-03 (git) | ídem | sin verificar | ídem. Dice que `layers.toml` está «sin trackear» y que `surface/` «no pertenece»; `contracts/identity.toml` hoy los declara |
| `propuesta/diag-a-salud.md` | 2026-10-03 (git) | ídem | sin verificar | ídem. Sobre el CI y la protección de rama, no recomprobado |
| `docs/README.md` | 2026-10-20 (git) | sin firma | vigente | Índice de `docs/`; apunta a `anchoring.md` y `provenance.md`. Declara como «historical proposals» a `target_architecture` y `migration_strategy` (l.15). La lista «Current Model Mapping» (l.17-24) no se recomprobó |
| `docs/addressability_model.md` | 2026-10-16 (git) | sin firma | vigente | Dice que «Everything here is exercised by `tests/test_address_surface.py`» (l.5) y el archivo existe. Documenta `sldb legacy` como «the compatibility spelling», que `desk/drawer/plans/direccion-unica-estructural-y-semantica/README.md:13-16` quiere reemplazar (borrador, sin ejecutar) |
| `docs/architecture_map.md` | 2026-10-18 (git) | sin firma | reemplazado | l.3: «Historical dependency snapshot. Entries such as `nldb.__main__` ... refer to an earlier source tree; this file is not a current import map. See the verified source map» (`architecture/current-source-tree.md`). Sigue citando `nldb.*` |
| `docs/ast_query_primitives.md` | 2026-09-15 (git) | sin firma | vigente | l.3: «Verified against the working tree on 2026-09-13». `docs/README.md:15` lo recomienda como comportamiento verificado. Fecha de verificación de hace 2,5 meses |
| `docs/cli-envelope.md` | 2026-10-20 (git) | sin firma | vigente | l.3: «Estado (2026-10-19): opcional». Remite a `src/sldb/cli/envelope.py`. Marca con `<!-- gone -->` dos tipos de error que ya no existen (l.34-35) |
| `docs/composition_modes.md` | 2026-10-17 (git) | sin firma | vigente | l.3: «Verified against the working tree on 2026-10-01». Remite a `tests/test_composition.py` (existe). `docs/README.md:15` lo recomienda |
| `docs/documentation-review.md` | 2026-10-18 (git) | sin firma | vigente | l.3: «Reviewed on 2026-09-13 ... a findings register, not a claim that the entire documentation corpus ... audited». Varios hallazgos con «Resolved on 2026-09-14»: registro mezclado de abiertos y cerrados. Lo citan `README.md`, `composition_modes.md`, `self-documentation.md` |
| `docs/export_provenance_contract.md` | 2026-08-18 (git) | sin firma | sin verificar | Dice que cada nodo exportado lleva `doc_address` como «`doc.MyModel.MyDocument`» (l.10), mientras `addressability_model.md:119` dice que la identidad de exportación es `sldb://document/<Model>:<doc>`. 23 líneas, escrito antes de los otros |
| `docs/faq.md` | 2026-11-04 (git) | sin firma | vigente | `docs/README.md` y `docs/workspaces.md:36` lo señalan como punto de entrada. Contiene el comando «`sldb faq`», cuyo manejo está registrado como defecto resuelto en `documentation-review.md:27` |
| `docs/handoff-2026-10-17.md` | 2026-10-17 (git) | «el agente de sldb» (pane herdr), para el agente siguiente | sin verificar | Traspaso de una sesión: commits, ramas y versión 0.1.9 de entonces; «El usuario pidió explícitamente: **todo en main, sin worktrees**» (l.14-15), sin fecha ni cita. Es un estado puntual, no una regla |
| `docs/migration_strategy.md` | 2026-10-17 (git) | sin firma | reemplazado | l.3: «Historical proposal, predating the 2026-09-07 freeze note ... not a statement of implemented packages». Remite a `architecture/current-source-tree.md` y `documentation-review.md`. Marca con `<!-- gone -->` una referencia a `load_store_index()` |
| `docs/packaging instructions.md` | 2026-04-22 (git) | sin firma | sin verificar | Lista genérica de empaquetado («Use this checklist whenever a repo should ship as a serious package»); no dice nada propio de sldb. Es el documento más antiguo del grupo |
| `docs/self-documentation.md` | 2026-11-04 (git) | sin firma | vigente | `docs/README.md:5` y varios planes lo citan; describe `selfdoc scan/sync/check`, que existen en `src/sldb/selfdoc/`. Remite a `spec2viz` (l.85) y a `architecture/spec2viz/python-ast.yml`; `spec2viz` está retirado |
| `docs/target_architecture.md` | 2026-10-03 (git) | sin firma | reemplazado | l.3: «Historical design proposal, predating the 2026-09-07 freeze note — a note that the 223 commits after it contradict ... Package boundaries below are candidates, not separately shipped components. Use the current source map». Propone seis contextos (`SLDB-Core`, `Runtime`, `Store`, `Query`, `Links`, `CLI`) que no coinciden con las cinco unidades de `propuesta/06` ni con los cuatro anillos del plan `ejes-y-anillos` |
| `docs/user-manual.md` | 2026-11-17 (git) | sin firma, voseo | sin verificar | l.3-4: «Todo lo que aparece acá fue ejecutado contra un store real antes de escribirse». Nadie lo cita como autoridad. Mezcla definición del producto (§1) con tutorial |
| `docs/versionado-y-colaboracion.md` | 2026-11-16 (git) | sin firma | sin verificar | Investigación previa a un protocolo de edición concurrente; «no implementa el protocolo» (l.4-5). §0 fechado 2026-09-21; §«Journal» actualizado el 2026-11-04. Mezcla fechas |
| `docs/workspaces.md` | 2026-05-26 (git) | sin firma | sin verificar | Habla de tres capas «sldb / specyaml / opsys» y de «the sibling `../deskops` repo ... the current local repo name for the opsys workspace» (l.23). `specyaml` no existe en el workspace; el nombre vigente es specIR (`AGENTS.md` del workspace) |
| `docs/sldb_ast_architecture.spec.yaml` | 2026-08-19 (git) | sin firma | sin verificar | 4.354 líneas de nodos `module_sldb_*` generados de un árbol de agosto (id `sldb`, versión «1.0»). `propuesta/00-DIAGNOSTICO.md:129-131` dice que de sus 17 nombres de arquitectura 16 ya no corresponden. `desk/drawer/plans/spec-de-producto-de-sldb/README.md:11-12` dice que los `.spec.yaml` «describen cómo está construido sldb y se ponen al día con este» |
| `docs/sldb_federated_topology.spec.yaml` | 2026-08-18 (git) | sin firma | sin verificar | 28 líneas, cuatro nodos, versión «1.0». `propuesta/02-QUE-ES-ESTE-REPO.md:182` cuenta «4 specs de agosto sin referencias» como huérfanos |
| `docs/sldb_model_lifecycle.spec.yaml` | 2026-08-18 (git) | sin firma | sin verificar | Usa `hash_a`, alias deprecado de `store_hash` (`versionado-y-colaboracion.md:21`). Huérfano según `02:182` |
| `docs/sldb_query_engine.spec.yaml` | 2026-08-18 (git) | sin firma | sin verificar | Flujo `st.*`/`se.*`/`gse.*`. Huérfano según `02:182` |
| `docs/surface/OPERACIONALIZACION-VISTAS.md` | 2026-09-30 (git y l.3) | sin firma | borrador | l.3: «Estado: borrador para revisión. Fecha: 2026-09-30». Tabla «Estado de implementación (2026-09-30)» (l.12-25) dice qué se construyó; remite a `surface/src/views/atoms/` |
| `docs/surface/PROPUESTA-SUPERFICIE.md` | 2026-09-29 (git); l.4 dice 2026-09-28 | sin firma | borrador | l.3: «Estado: borrador para revisión». Reemplaza a `docs/requests/anchoring-surface-proposal.md`. El plan de 2026-11-25 `superficie-como-contrato-de-editores` y el ADR `surface-is-an-editor-contract.md` lo desplazan; `UIs/sldb-ui` está archivado. Nombra la «wiki MEPU» (l.22) y una rama `refactor-target` (l.17.3) |
| `docs/surface/sldb_surface.md` | 2026-10-17 (git) | sin firma; es una transcripción de conversación entre un hablante y un asistente, sin nombres | sin verificar | No dice quién habla ni cuándo. Es prosa hablada («Eh, una... Ya una superficie es como lo superficial»). Duda del extractor: el primer hablante podría ser JP, pero el texto no lo dice, así que no se le atribuye |
| `docs/surface/tasks/README.md` y `T1`..`T10` (11 archivos) | 2026-09-29 a 2026-10-17 (git) | sin firma | sin verificar | Solo se leyó `README.md`: tabla con T1-T10, casi todas «hecho», T8 «pendiente». No se leyeron los diez archivos de tarea |
| `docs/requests/anchoring-surface-proposal.md` | 2026-09-29 (git; `created: 2026-09-28`) | sin firma | reemplazado | Front matter `status: superseded` y l.14: «Superseded por `docs/surface/PROPUESTA-SUPERFICIE.md` (2026-09-28) ... Se conserva como registro historico» |
| `docs/requests/anchoring-surface.yml` | 2026-09-29 (git) | sin firma | sin verificar | Spec de componentes de la propuesta reemplazada; nada dice si sigue |
| `docs/requests/model-path-not-portable.md` | 2026-09-30 (git) | sin firma | sin verificar | `status: open`, `priority: p2`, `created: 2026-09-30`. Mide 84 rutas absolutas en un repo `AgentsKBs` que no está en el workspace |
| `docs/requests/sldb-knowledge-graph-integration.md` | 2026-11-06 (git); `created: 2026-04-22` | sin firma | sin verificar | `status: open`. Habla de `wiki_compiler`, `kg_db` y `extract-kg_db-from-hum.md`: ninguno de los tres existe en el workspace. Define una división de trabajo que el plan `grafo-datalog-daemon` contradice (ver Contradicciones) |
| `docs/requests/sldb-ontology-feature-request.md` | 2026-10-17 (git); `created: 2026-04-22` | sin firma | sin verificar | `status: open`. `propuesta/00-DIAGNOSTICO.md:134-136` dice que documenta `sldb ontology` «en 8 invocaciones. El comando nunca se construyó». Marca `<!-- gone -->` |
| `docs/requests/sldb-pandoc-fenced-div-support.md` | 2026-05-26 (git) | sin firma | sin verificar | `status: done`. Nota de validación; nada dice si sigue valiendo |
| `docs/requests/sldb-postulator-integration-guide.md` | 2026-05-26 (git) | sin firma | sin verificar | `status: done`. Guía de un pipeline externo (Postulator) que no está en el workspace |
| `docs/requests/structural-noise-detection.md` | 2026-09-29 (git) | sin firma; «Origen: KB `knowledge_antonia-cobranza`» | sin verificar | «Estado: pedido». `docs/surface/tasks/README.md` lista T6 «Ruido estructural: bloquear al registrar» como «hecho»; no se verificó que sea este pedido |
| `docs/opsys/primitives/README.md` | 2026-11-06 (git, carpeta) | sin firma | sin verificar | 937 líneas, solo leídas las primeras. Describe primitivas de un sistema operativo de desk. `docs/workspaces.md:11` dice que la lógica de opsys «belongs there [en deskops], not in sldb infra» |
| `docs/opsys/bridge_primitives/README.md` | 2026-11-06 (git, carpeta) | sin firma | sin verificar | 315 líneas, solo leídas las primeras. Ídem |
| `docs/opsys/cli_grammar/README.md` | 2026-11-06 (git, carpeta) | sin firma | sin verificar | 371 líneas, solo leídas las primeras. l.5: «This document proposes a canonical CLI grammar for the `opsys` primitive system». Es una propuesta |
| `docs/opsys/how_to_report/README.md` | 2026-11-06 (git, carpeta) | sin firma | reemplazado | «The canonical home for this guide is now the sibling `deskops` repo ... This local copy is now only a forwarding note» |
| `docs/opsys/how_to_test_ux_cli/README.md` | 2026-11-06 (git, carpeta) | sin firma | reemplazado | Ídem |
| `docs/ui-workbench/MANUAL_DE_USUARIO_Y_ESPECIFICACION_UI.md` | 2026-11-06 (git) | sin firma | sin verificar | Habla de «Mindmup + Wiki + Spec2Viz + Model Studio» (l.3) y de la «UI de deskops» como producto (l.25). Se leyeron solo 25 de 131 líneas y una búsqueda por palabras clave |
| `desk/drawer/plans/direccion-unica-estructural-y-semantica/README.md` | 2026-11-26 (l.3) | agente; menciona decisiones de JP | borrador | l.3-6: «Estado: **borrador** (corregido el 2026-11-26). JP aprobó la idea de dos espacios de direcciones bajo el store; no aprobó este plan ni su ejecución ... `execution_authorized: false`» |
| `desk/drawer/plans/direccion-unica-estructural-y-semantica/dag.yaml` | 2026-11-26 (git) | sin firma | borrador | `status: draft`, `execution_authorized: false`, `revision: 3` |
| `desk/drawer/plans/ejes-y-anillos-de-operaciones/README.md` | 2026-11-26 (l.3) | agente; marca qué fijó JP y qué es lectura del agente | borrador | l.3-5: «Estado: **registro de una revisión en curso con JP**. No es una decisión cerrada ni un plan de ejecución» |
| `desk/drawer/plans/grafo-datalog-daemon/alcance.md` | 2026-11-24 (l.3) | agente | borrador | l.3: «plan en drawer, `execution_authorized: false`». `spec-de-producto-de-sldb/README.md:154-158` dice que reabre P1 por el requisito de Postgres |
| `desk/drawer/plans/grafo-datalog-daemon/brief.md` | 2026-11-24 (l.3) | agente, sobre un encargo de JP del 2026-11-23 | borrador | Ídem |
| `desk/drawer/plans/grafo-datalog-daemon/decisiones.md` | 2026-11-24 (git) | agente; tabla con columna «Actor» | borrador | Cuatro pendientes de JP (P1-P4) sin resolver |
| `desk/drawer/plans/grafo-datalog-daemon/dag.yaml` | 2026-11-24 (git) | sin firma | borrador | `status: draft`, `execution_authorized: false` |
| `desk/drawer/plans/grafo-operable/alcance.md` | 2026-11-16 (git) | agente | sin verificar | «Estado de partida de sldb (verificado 2026-11-04)». Es una foto de inicio de un plan ya entregado; cita `propuesta/07-LO-QUE-FALTA.md:190` (l.7) |
| `desk/drawer/plans/grafo-operable/brief.md` | 2026-11-16 (l.3: 2026-11-04) | agente; encargo y decisiones del «dueño» | sin verificar | l.3 dice «ninguna tarea activa, `execution_authorized: false`», pero `dag.yaml` dice `status: delivered` («Entregado 2026-11-07»): el texto quedó viejo |
| `desk/drawer/plans/grafo-operable/cierre.md` | 2026-11-16 (git) | agente; cierre de una revisión en frío | sin verificar | l.17: «`status: reviewed_pending_promotion`», contradicho por `dag.yaml` (`delivered`) |
| `desk/drawer/plans/grafo-operable/context-review-guide.md` | 2026-11-16 (git) | agente | sin verificar | Guía de procedimiento de revisión; no afirma qué es sldb. Leídas solo las primeras líneas |
| `desk/drawer/plans/grafo-operable/decisiones.md` | 2026-11-24 (git) | agente; tabla D1-D8 con actor «Dueño» y fecha | vigente | D1-D4 y D6-D8 las toma el dueño con fecha; D5 la revierte `D5-rev` en la misma tabla, y `grafo-datalog-daemon/decisiones.md` la repite. `spec-de-producto-de-sldb/README.md:140` se apoya en la reversión |
| `desk/drawer/plans/grafo-operable/dag.yaml` | 2026-11-16 (git) | sin firma | sin verificar | `status: delivered`, `delivery_note: 'Entregado 2026-11-07 ...'`. Solo se leyó el estado. La carpeta `reviews/` no se leyó |
| `desk/drawer/plans/pedidos-de-specir-y-graph-ui/README.md` | 2026-11-25 (l.3) | agente | vigente | l.3: «Reescrito el 2026-11-25. Las decisiones y su porqué están en `docs/architecture/`» (cuatro ADR). `dag.yaml` dice `status: accepted`. `AGENTS.md` del workspace cita este plan |
| `desk/drawer/plans/pedidos-de-specir-y-graph-ui/dag.yaml` | 2026-11-25 (git) | sin firma | vigente | `status: accepted`, `as_of: '2026-11-25'` |
| `desk/drawer/plans/spec-de-producto-de-sldb/README.md` | 2026-11-27 (git; l.3: 2026-11-26) | agente; marca cada punto como «JP (con fecha)» o «lectura» | borrador | l.3: «Estado: **borrador 0, esqueleto** ... No autoriza ejecutar nada». Corrige un error propio: «hasta el 2026-11-27 este punto decía "un grafo de documentos Markdown". Estaba mal» (l.51-52) |
| `desk/drawer/plans/superficie-como-contrato-de-editores/README.md` | 2026-11-25 (l.3) | agente | vigente | l.3: «Reescrito el 2026-11-25. La decisión ... está en `docs/architecture/surface-is-an-editor-contract.md`». `AGENTS.md` del workspace lo cita como lectura previa a diseñar interfaces. Texto sin verificación de código |

## Fichas

Cada ficha sigue el orden: Afirmación; Cita; Quién lo dice; Fecha; Tipo; Razón dada; Estado de la fuente. Los números de línea son los del archivo y se comprobaron al leerlo. «Documento (autor no firmado)» significa que el texto no atribuye la afirmación a nadie. En `propuesta/` quien habla es un agente en primera persona; no se le llama dueño.

### Grupo A. Qué es sldb

**P-001**
- **Afirmación**: sldb no es una biblioteca de Markdown; Markdown es una de sus superficies.
- **Cita**: «La identidad que declaré en `02` dice «convierte Markdown estructurado en objetos validados y de vuelta». Eso describe **una** de sus superficies, y la confunde con el sistema.» (`propuesta/03-QUE-ES-REALMENTE.md:3-5`)
- **Quién lo dice**: agente (primera persona, sin firma).
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «si un símbolo de Python —una clase, una función— se puede representar y operar acá, entonces Markdown no es el dominio. Es un formato de entrada.» (`03:7-9`)
- **Estado de la fuente**: vigente.

**P-002**
- **Afirmación**: sldb es un sistema de representación anclada y operable, con cuatro propiedades: anclaje verificable, direccionabilidad por campo, operaciones de grafo sobre la misma estructura y reversibilidad.
- **Cita**: «No es un conversor de formato. Es un **sistema de representación anclada y operable**, con cuatro propiedades que ningún conversor tiene» (`propuesta/03-QUE-ES-REALMENTE.md:111-112`; las cuatro, en l.114, 130, 140 y 150)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «Eso no es documentación: es una proyección con verificación de integridad.» (`03:126-127`, sobre el anclaje); sobre la reversibilidad: «Eso es lo que hace que la representación sea un lugar donde *trabajar*, y no solo un volcado para leer.» (`03:153-154`)
- **Estado de la fuente**: vigente.

**P-003**
- **Afirmación**: la identidad corregida de sldb es representar cualquier cosa con estructura derivable de forma determinista como documentos direccionables, consultables, anclados a su origen y reversibles a su superficie.
- **Cita**: «un sistema para representar cualquier cosa con estructura derivable de forma determinista —documentos, código, interfaces— como documentos direccionables, consultables, anclados a su origen y reversibles a su superficie» (`propuesta/03-QUE-ES-REALMENTE.md:163`)
- **Quién lo dice**: agente. La misma frase está en `contracts/identity.toml:10-14` (contrato, otro orden de autoridad; no se evaluó aquí).
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «Lo que el sistema promete. «Biblioteca de Markdown» promete conversión. «Representación anclada» promete que la estructura se mantiene verdadera respecto de su origen, y eso es una promesa mucho más fuerte y más difícil.» (`03:173-175`)
- **Estado de la fuente**: vigente.

**P-004**
- **Afirmación**: Markdown es la superficie autorada y los árboles sintácticos de código son la superficie derivada; el núcleo no los distingue.
- **Cita**: «Markdown es la superficie **autorada**: la que un humano escribe. Los árboles sintácticos de código son la superficie **derivada**: la que una máquina extrae. El núcleo no distingue, y esa indistinción es el producto.» (`propuesta/03-QUE-ES-REALMENTE.md:165-167`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «1.368 de los 1.551 documentos del almacén no vienen de Markdown. Vienen de árboles sintácticos de código.» (`03:74-75`)
- **Estado de la fuente**: vigente.

**P-005**
- **Afirmación**: `selfdoc` es producto, no autoaplicación: es el segundo adaptador de superficie.
- **Cita**: «Eso significa que `selfdoc` es **producto**, no autoaplicación. Es el segundo adaptador de superficie del sistema, igual que `MarkdownASTHandler` es el primero.» (`propuesta/03-QUE-ES-REALMENTE.md:199-201`)
- **Quién lo dice**: agente (corrige su propia clasificación de `02`).
- **Fecha**: 2026-10-03 (git).
- **Tipo**: decisión.
- **Razón dada**: «Ninguno [de los modelos] nombra este repositorio. Son adaptadores de dominio: Python, interfaz de línea de comandos.» (`03:195-196`)
- **Estado de la fuente**: vigente.

**P-006**
- **Afirmación**: la identidad de sldb era «una biblioteca que convierte Markdown estructurado en objetos validados y de vuelta, más la aplicación de esa biblioteca a sí misma».
- **Cita**: «**Una biblioteca que convierte Markdown estructurado en objetos validados y de vuelta, más la aplicación de esa biblioteca a sí misma como primer caso de uso y como prueba viva de que funciona a escala.**» (`propuesta/02-QUE-ES-ESTE-REPO.md:90-92`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato (descartado por el propio autor en `03`).
- **Razón dada**: «Con ella, cada directorio tiene un lugar y la pregunta «¿esto pertenece?» se puede responder.» (`02:101-102`)
- **Estado de la fuente**: reemplazado (por `03`).

**P-007**
- **Afirmación**: sldb es un motor que mantiene un documento, una base de datos y un grafo como tres caras de lo mismo, a partir de un solo contrato.
- **Cita**: «**Un motor que mantiene un documento, una base de datos y un grafo como tres caras de lo mismo, a partir de un solo contrato.**» (`docs/user-manual.md:10-11`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-11-17 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «Ninguna es la original. No hay fuente y salida, no hay original y copia. Hay un contrato y tres proyecciones equivalentes.» (`user-manual.md:22-23`)
- **Estado de la fuente**: sin verificar.

**P-008**
- **Afirmación**: si las tres caras (documento, store, grafo) no calzan, falla el motor, no una de ellas.
- **Cita**: «Si dos no calzan, no es que una mienta: es que el motor falló, y hay un diagnóstico específico que te dice cuál y por qué.» (`docs/user-manual.md:25-26`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-11-17 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: sin verificar.

**P-009**
- **Afirmación**: sldb no es un editor de Markdown, ni una base de datos con export, ni un generador de documentación.
- **Cita**: «**No es un editor de Markdown.** El Markdown es cómo se guarda. **No es una base de datos con export.** No hay dos cosas que sincronizar. **No es un generador de documentación.** No hay "fuente" y "salida".» (`docs/user-manual.md:30-32`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-11-17 (git).
- **Tipo**: principio candidato (no-metas).
- **Razón dada**: «No hay dos cosas que sincronizar.» (`user-manual.md:31`)
- **Estado de la fuente**: sin verificar.

**P-010**
- **Afirmación**: un `StructuredNLDoc` declara un contrato del que se derivan tres representaciones equivalentes (Markdown, índice del store, grafo) y ninguna es sustrato de otra.
- **Cita**: «de ese contrato se derivan tres representaciones equivalentes: el documento Markdown, el índice del store y el grafo. Ninguna es sustrato de otra.» (`docs/surface/PROPUESTA-SUPERFICIE.md:46-48`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-09-29 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.

**P-011**
- **Afirmación**: «todo texto tiene tres superficies de representación»: superficie (sintaxis, gramática, estilo), significado (átomos) y la topología que los conecta.
- **Cita**: «La idea es que todo texto tiene tres superficies de representación, ¿no es cierto?» (`docs/surface/sldb_surface.md:3`); «tienes superficie, átomos de significado, y la topología que los conecta» (`sldb_surface.md:11`)
- **Quién lo dice**: documento (transcripción sin nombres de hablante; la segunda cita es de quien responde, un asistente). Duda del extractor: podría ser palabra de JP, pero el texto no lo atribuye.
- **Fecha**: 2026-10-17 (git).
- **Tipo**: principio candidato.
- **Razón dada**: la tercera «es un poco como la abstracción» de la segunda; son «ortogonales» (`sldb_surface.md:13-15`).
- **Estado de la fuente**: sin verificar.

**P-012**
- **Afirmación**: SLDB no conoce «atoms» ni «anchors»: conoce documentos gobernados por un contrato.
- **Cita**: «`DomainAtom`, `RuleAtom`, `ConversationStep` son tipos de documento, no categorías especiales del sistema. SLDB no conoce "atoms" ni "anchors": conoce documentos gobernados por un contrato.» (`docs/surface/PROPUESTA-SUPERFICIE.md:429-431`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-09-29 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.

**P-013**
- **Afirmación**: la store es un grafo cuyos nodos son store, modelo, campo de modelo, tipo de relación, documento, sección, tag y ancla; un valor dentro de un documento no es un nodo.
- **Cita**: «Un valor dentro de un documento no es un nodo: es el documento más una ruta en sus campos.» (`desk/drawer/plans/ejes-y-anillos-de-operaciones/README.md:26`)
- **Quién lo dice**: agente («Medido en el store de sldb el 2026-11-25», l.17).
- **Fecha**: 2026-11-26.
- **Tipo**: hecho de implementación / mecanismo.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.

**P-014**
- **Afirmación**: sldb no guarda las fuentes: guarda lo que sigue de ellas (qué marcó, hashes, anclajes y relaciones), y compara hashes y no archivos.
- **Cita**: «sldb no guarda las fuentes: guarda lo que sigue de ellas (qué marcó, sus hashes, sus anclajes y sus relaciones). Un documento puede seguirse entero, a medias o en un par de campos; por eso compara hashes y no archivos (JP, 2026-11-27).» (`desk/drawer/plans/spec-de-producto-de-sldb/README.md:48-50`)
- **Quién lo dice**: dueño (JP, 2026-11-27, según el documento).
- **Fecha**: 2026-11-27.
- **Tipo**: principio candidato.
- **Razón dada**: «por eso compara hashes y no archivos».
- **Estado de la fuente**: borrador.

**P-015**
- **Afirmación**: lo genérico de una base va en sldb; deskops, specIR y todo lo demás son plugins.
- **Cita**: «**Lo genérico de una base va en sldb; deskops, specIR y todo lo demás son plugins** (JP, 2026-11-26). Un mecanismo que cualquier store puede usar es de sldb. Un plugin declara su contenido encima.» (`desk/drawer/plans/spec-de-producto-de-sldb/README.md:53-56`)
- **Quién lo dice**: dueño (JP, 2026-11-26, según el documento).
- **Fecha**: 2026-11-26.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.

**P-016**
- **Afirmación**: sldb debe seguir siendo genérico; los conceptos propios de un flujo de trabajo viven en los modelos del consumidor.
- **Cita**: «SLDB should stay generic: it owns structured Markdown contracts, tracked document identity, validation, composition, semantic indexes, and semantic export.» (`docs/faq.md:302`); «Promote a pattern into SLDB only when it is reusable across unrelated projects and does not encode one workflow domain.» (`faq.md:304`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-11-04 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna explícita.
- **Estado de la fuente**: vigente.
- **Duda del extractor**: la lista «structured Markdown contracts» repite la visión de «Markdown» que `03` corrigió.

**P-017**
- **Afirmación**: el trabajo de workflow de opsys no debe filtrarse a la infraestructura genérica de sldb, ni sldb debe embeber supuestos de workflow.
- **Cita**: «Changes to opsys-owned surfaces should not leak into sldb's generic infrastructure. Conversely, sldb should not embed workflow-specific assumptions.» (`docs/workspaces.md:15`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-05-26 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: sin verificar.

**P-018**
- **Afirmación**: el código explica el cómo; la documentación indexa el código y explica el porqué, el qué y el cuándo; los espacios de trabajo en Markdown hacen consultable el estado operativo temporal.
- **Cita**: «code explains the `how` / documentation indexes the code and explains the `why`, `what`, and `when` / tracked Markdown workspaces make temporary operational state queryable» (`docs/workspaces.md:19-21`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-05-26 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: sin verificar.

**P-019**
- **Afirmación**: Git es el registro histórico duradero; el store es la capa de enrutamiento consultable vigente.
- **Cita**: «Git remains the durable historical record. The store is the current queryable routing layer.» (`docs/workspaces.md:46`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-05-26 (git).
- **Tipo**: decisión.
- **Razón dada**: ninguna.
- **Estado de la fuente**: sin verificar.
- **Duda del extractor**: `docs/versionado-y-colaboracion.md:35-40` dice lo mismo para el journal retirado el 2026-11-04 («el pasado del árbol es la historia de git de sus shards»); es consistente, pero esa fecha es posterior a `workspaces.md`.

**P-020**
- **Afirmación**: el store no reemplaza los archivos Markdown ni se vuelve la fuente de verdad del texto.
- **Cita**: «It does not replace your Markdown files and it does not become the canonical source-of-truth for the document text.» (`docs/faq.md:22`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-11-04 (git).
- **Tipo**: decisión.
- **Razón dada**: ninguna.
- **Estado de la fuente**: vigente.
- **Duda del extractor**: choca con P-014 («sldb no guarda las fuentes») solo en el matiz; ver Contradicciones.

**P-021**
- **Afirmación**: «El Markdown sigue siendo canónico; la dirección es cómo se llega a él».
- **Cita**: «The store is a database of addressable fields over Markdown. You never open a Markdown file to read or change a value: you name the value by address and SLDB reads it, filters it, or rewrites the file for you. The Markdown stays canonical; the address is how you reach into it.» (`docs/addressability_model.md:3`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-10-16 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: vigente.

### Grupo B. Direccionamiento, lectura y escritura

**P-022**
- **Afirmación**: se lee y se escribe por dirección, y SLDB es dueño del archivo.
- **Cita**: «**Read and write by address. SLDB owns the file.**» (`docs/addressability_model.md:9`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-10-16 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna; el mecanismo de escritura sigue: «SLDB re-renders the whole document from the updated payload, checks the roundtrip, writes the file, updates `hash_c`/`hash_d`, rebuilds the semantic index, and cascades `hash_a`.» (`addressability_model.md:12`)
- **Estado de la fuente**: vigente.

**P-023**
- **Afirmación**: las direcciones de documento y de campo son las estables; las de sección y las posiciones de lista no lo son.
- **Cita**: «**Document and field addresses are the stable ones.**» (`docs/addressability_model.md:108`); «**Section paths break when a heading changes.** Treat them as navigational, not as long-lived links.» (`addressability_model.md:109`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-10-16 (git).
- **Tipo**: decisión / hecho de implementación.
- **Razón dada**: «A doc name is fixed at `track`/`create`; field names come from the model template.» (`addressability_model.md:108`)
- **Estado de la fuente**: vigente.

**P-024**
- **Afirmación**: un predicado que ningún evaluador entiende es un error, nunca un resultado vacío.
- **Cita**: «A predicate no evaluator parses is an error (`WherePredicateError`), never an empty result: the query stops with a message naming the predicate.» (`docs/addressability_model.md:75`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-10-16 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: vigente.

**P-025**
- **Afirmación**: una dirección acota la respuesta, no el trabajo; es una limitación del motor y no parte del contrato.
- **Cita**: «Addresses narrow the *answer*, not the *work*. This is an engine limitation, not part of the contract» (`docs/addressability_model.md:115`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-10-16 (git).
- **Tipo**: hecho de implementación (separa contrato de implementación).
- **Razón dada**: «a seek that goes index → path → one extraction is the obvious optimization and changes nothing above.» (`addressability_model.md:115`)
- **Estado de la fuente**: vigente.

**P-026**
- **Afirmación**: hay dos espacios de direcciones, estructural y semántico, bajo el namespace del store e independientes de dónde vive la cosa en disco.
- **Cita**: «D1 | Hay dos formas de dirección, estructural y semántica, las dos bajo el namespace que da un store e independientes de dónde vive la cosa en disco.» (`desk/drawer/plans/direccion-unica-estructural-y-semantica/README.md:22`)
- **Quién lo dice**: dueño (el documento dice «D1, D4 y D5 son de JP», l.18; fecha de la decisión 2026-11-25 según `ejes-y-anillos.../README.md:33-34`).
- **Fecha**: 2026-11-25.
- **Tipo**: decisión.
- **Razón dada**: «Sin una dirección única no se puede escribir la taxonomía de comandos.» (`direccion-unica.../README.md:16`)
- **Estado de la fuente**: borrador.

**P-027**
- **Afirmación**: un modelo se califica con el store dueño, y una arista puede terminar en cualquier dirección estructural, no solo en un documento.
- **Cita**: «D4 | Un modelo se califica con el store dueño. | D5 | Una arista puede terminar en cualquier dirección estructural, no solo en un documento.» (`desk/drawer/plans/direccion-unica-estructural-y-semantica/README.md:25-26`); «D4 y D5 las confirmó JP el 2026-11-26 ("esto lo definimos ayer, sí")» (`README.md:30`)
- **Quién lo dice**: dueño (JP, 2026-11-26, según el documento).
- **Fecha**: 2026-11-26.
- **Tipo**: decisión.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.

**P-028**
- **Afirmación**: la compatibilidad con los ids actuales no limita el diseño de la dirección única.
- **Cita**: «D7 | Lo que haya que migrar se migra; la compatibilidad con los ids actuales no limita el diseño.» (`desk/drawer/plans/direccion-unica-estructural-y-semantica/README.md:28`)
- **Quién lo dice**: agente («el resto es propuesta sin cerrar», l.18).
- **Fecha**: 2026-11-26.
- **Tipo**: decisión (propuesta sin cerrar).
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.

**P-029**
- **Afirmación**: ninguna superficie debe escribir Markdown directo; se escribe el payload y sldb renderiza y verifica el round-trip.
- **Cita**: «6. **Nunca escribir markdown.** Se escribe payload; SLDB renderiza y verifica el round-trip.» (`docs/surface/PROPUESTA-SUPERFICIE.md:353-354`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-09-29 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.
- **Duda del extractor**: `docs/README.md:13` repite «never writes Markdown directly» para la superficie web.

**P-030**
- **Afirmación**: una escritura con conflicto no pisa: ante 409 se muestra el conflicto, y el cliente nunca mergea solo.
- **Cita**: «Editar escribe al atom, con `content_hash` como `expected`. Si vuelve 409, mostrar conflicto; nunca pisar.» (`docs/surface/PROPUESTA-SUPERFICIE.md:347-348`); «El cliente **nunca mergea solo**» (`docs/versionado-y-colaboracion.md:144`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-09-29 y 2026-11-16 (git).
- **Tipo**: decisión (el segundo es una propuesta de protocolo, «no implementa el protocolo», `versionado.md:4-5`).
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador (`PROPUESTA-SUPERFICIE`) y sin verificar (`versionado`).

**P-031**
- **Afirmación**: no se reimplementan composición, resolución de referencias, índice inverso ni round-trip: sldb los tiene.
- **Cita**: «7. **No reimplementar** composición, resolución de referencias, índice inverso ni round-trip: SLDB los tiene.» (`docs/surface/PROPUESTA-SUPERFICIE.md:355-356`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-09-29 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «SLDB los tiene».
- **Estado de la fuente**: borrador.

**P-032**
- **Afirmación**: el id de un documento es la hoja de una ruta semántica; la identidad la da la posición en el DAG, no el string.
- **Cita**: «El id no es un string plano: es **la hoja de una ruta semántica**.» (`docs/surface/PROPUESTA-SUPERFICIE.md:592`); «No miente nunca, porque lo que da identidad es la **posición en el DAG**, no el string.» (`PROPUESTA-SUPERFICIE.md:599-600`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-09-29 (git).
- **Tipo**: decisión (propuesta).
- **Razón dada**: «Si el contenido cambia, el título cambia, y la hoja cambia con él. No miente nunca» (`PROPUESTA-SUPERFICIE.md:599-600`).
- **Estado de la fuente**: borrador.
- **Duda del extractor**: `direccion-unica-estructural-y-semantica` (D2) propone ids por ruta estructural, no por hoja semántica: dos esquemas de identidad en papeles de distinto estado.

**P-033**
- **Afirmación**: por ahora la composición es determinista; una composición por consulta, si llega, debe congelarse.
- **Cita**: «**Decisión tomada: por ahora la composición es determinista.** Listas explícitas de atoms; el documento dice exactamente qué contiene.» (`docs/surface/PROPUESTA-SUPERFICIE.md:618-619`)
- **Quién lo dice**: documento (autor no firmado; «Decisión tomada» sin decir quién).
- **Fecha**: 2026-09-29 (git).
- **Tipo**: decisión.
- **Razón dada**: «Cuando se incorpore, debe traer congelamiento: resolver la consulta una vez, dejarla escrita y que no se mueva sola.» (`PROPUESTA-SUPERFICIE.md:621-622`)
- **Estado de la fuente**: borrador.

**P-034**
- **Afirmación**: la composición es de solo render; un cambio en el hijo vuelve rancio al padre y eso es una pregunta de grafo, pero no hay edición hacia atrás.
- **Cita**: «changing a child is what makes a composed parent stale, and that is now a graph question rather than a grep.» (`docs/composition_modes.md:42`); «What the edge does *not* give you is edit-through» (`composition_modes.md:46`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-10-17 (git; verificado 2026-10-01 según l.3).
- **Tipo**: hecho de implementación.
- **Razón dada**: ninguna.
- **Estado de la fuente**: vigente.

**P-035**
- **Afirmación**: un `Field(description=...)` es obligatorio: sin descripción el modelo no se define.
- **Cita**: «`Field(description=...)` es **obligatorio**. Sin descripción el modelo ni se define: tira `TypeError`. No es estilo, es parte del contrato.» (`docs/user-manual.md:71-72`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-11-17 (git).
- **Tipo**: decisión / hecho de implementación.
- **Razón dada**: «No es estilo, es parte del contrato.»
- **Estado de la fuente**: sin verificar.

**P-036**
- **Afirmación**: la proveniencia de un export debe conservar la cadena de verdad hasta el Markdown autorado.
- **Cita**: «When exporting SLDB document representations to downstream graph databases like KGDB, SLDB must preserve the exact chain of truth back to the authored Markdown source.» (`docs/export_provenance_contract.md:4`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-08-18 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «KGDB can confidently offer reverse-navigation» (`export_provenance_contract.md:23`).
- **Estado de la fuente**: sin verificar.

**P-037**
- **Afirmación**: sldb no debe emitir aristas propias de un flujo de trabajo ni de dependencias de código como parte de la verdad semántica exportada.
- **Cita**: «SLDB should not emit workflow-specific graph edges or source-code dependency edges as part of that semantic truth.» (`docs/faq.md:322`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-11-04 (git).
- **Tipo**: decisión.
- **Razón dada**: ninguna (remite a `architecture/semantic-export-boundary.md`, no leído).
- **Estado de la fuente**: vigente.
- **Duda del extractor**: la afirmación sobre «source-code dependency edges» choca con el plan `ejes-y-anillos` (anillo 3, «lectura de código, grafo de proyecto») y con `03` (1.279 documentos del almacén vienen de `ast.parse`). Ver Contradicciones.

### Grupo C. Verificación, rechazo e identidad (criterios de cómo hay que ser)

**P-038**
- **Afirmación**: una identidad que no rechaza nada no es identidad.
- **Cita**: «Una identidad que no rechaza nada no es identidad. Esta rechaza:» (`propuesta/02-QUE-ES-ESTE-REPO.md:108`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «ahora el rechazo se sostiene en un criterio declarado, no en mi impresión de lo que un repositorio debería contener.» (`02:126-128`)
- **Estado de la fuente**: reemplazado (por `03`; el criterio no está contradicho, pero la identidad que lo instancia sí).

**P-039**
- **Afirmación**: una función del producto que el propio repositorio no use, no entra.
- **Cita**: «**una función del producto que el propio repositorio no use** — si no se puede autoaplicar, no entra; esa es la prueba» (`propuesta/02-QUE-ES-ESTE-REPO.md:110-111`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna más que «esa es la prueba».
- **Estado de la fuente**: reemplazado.

**P-040**
- **Afirmación**: no se escribe a mano documentación de algo derivable.
- **Cita**: «**documentación escrita a mano sobre algo derivable** — existiendo `selfdoc`, escribir a mano lo que se deriva es duplicar la fuente» (`propuesta/02-QUE-ES-ESTE-REPO.md:112-113`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «escribir a mano lo que se deriva es duplicar la fuente».
- **Estado de la fuente**: reemplazado.
- **Duda del extractor**: `propuesta/01-PROPUESTA.md:199` repite el criterio: «inventario desincronizado ... **derivar del código, no escribir a mano**».

**P-041**
- **Afirmación**: la regla que permite decidir qué pertenece importa más que un inventario de lo que sobra.
- **Cita**: «No un inventario de lo que sobra, sino **la regla que permite decidir**.» (`propuesta/02-QUE-ES-ESTE-REPO.md:217`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «la prueba de que la regla sirve es que rechazó la primera clasificación de quien la escribió.» (`02:218-219`)
- **Estado de la fuente**: reemplazado.

**P-042**
- **Afirmación**: el repositorio estaba declarado congelado pero no lo estuvo; la decisión fue declararlo activo.
- **Cita**: «Se tomó: **no ocurrió**.» (`propuesta/02-QUE-ES-ESTE-REPO.md:135`); «**Estado declarado: activo.** El README lo dice en su primera línea y `contracts/identity.toml` lo registra con la evidencia.» (`02:154-155`)
- **Quién lo dice**: documento (agente; «Se tomó» sin atribuir a JP).
- **Fecha**: 2026-10-03 (git).
- **Tipo**: decisión.
- **Razón dada**: «Importaba porque la identidad era indecidible mientras la contradicción siguiera en pie» (`02:158-159`).
- **Estado de la fuente**: reemplazado.
- **Duda del extractor**: la decisión sigue vigente por `docs/target_architecture.md:3` y `docs/migration_strategy.md:3`, que repiten «the repository is active»; solo el documento 02 como un todo quedó reemplazado.

**P-043**
- **Afirmación**: una puerta que nunca se equivoca sobre sí misma probablemente no mide nada.
- **Cita**: «Una puerta que nunca se equivoca sobre sí misma probablemente no está midiendo nada.» (`propuesta/README.md:116-117`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: lista cuatro casos en que las puertas rechazaron al propio autor (`propuesta/README.md:105-114`).
- **Estado de la fuente**: sin verificar.

**P-044**
- **Afirmación**: una puerta vacía es peor que ninguna.
- **Cita**: «Una puerta vacía es peor que ninguna: afirma una garantía que no está midiendo.» (`propuesta/03-QUE-ES-REALMENTE.md:222-223`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «La puerta siguió imprimiendo `PASS` — **porque su bucle de verificación ya no iteraba sobre nada**.» (`03:219-220`)
- **Estado de la fuente**: vigente.

**P-045**
- **Afirmación**: un rojo permanente en el integrador equivale a no tener puerta.
- **Cita**: «Una puerta que avisa en vez de interrumpir acaba en rojo permanente, y el rojo permanente es indistinguible de no tener puerta.» (`propuesta/README.md:98-99`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «Una puerta que avisa en vez de interrumpir acaba en rojo permanente.»
- **Estado de la fuente**: sin verificar.

**P-046**
- **Afirmación**: no se repara lo que no se puede verificar; la puerta se construye antes que la reparación.
- **Cita**: «No se repara lo que no se puede verificar.» (`propuesta/01-PROPUESTA.md:15`); «Construir la puerta antes de la reparación parece al revés, pero es lo único que distingue «arreglado» de «arreglado hasta que alguien lo rompa de nuevo».» (`01:23-25`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: la segunda cita lo es.
- **Estado de la fuente**: reemplazado.

**P-047**
- **Afirmación**: el criterio de terminado de una fase es que la puerta rechace algo que antes pasaba.
- **Cita**: «el criterio de terminado es que la puerta rechace algo que antes pasaba.» (`propuesta/01-PROPUESTA.md:8-9`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: reemplazado.

**P-048**
- **Afirmación**: una regla de proceso que exige juicio no se puede bloquear; se queda, marcada como aspiracional.
- **Cita**: «El tercer grupo es el importante: una regla de proceso que exige juicio **se queda, marcada**. Enunciarla junto a las otras hace que todas parezcan igual de firmes.» (`propuesta/07-LO-QUE-FALTA.md:140-142`); también `01:150-152`.
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «Enunciarla junto a las otras hace que todas parezcan igual de firmes.»
- **Estado de la fuente**: sin verificar.

**P-049**
- **Afirmación**: «existencia como prueba»: un documento que afirma tener un mecanismo que no existe es el antipatrón «estándares sin mecanismo».
- **Cita**: «Esto es **existencia como prueba**: los documentos existen, y su existencia se toma por evidencia de que la función está cubierta.» (`propuesta/00-DIAGNOSTICO.md:139-140`); «El documento afirma tener un mecanismo que no existe.» (`00:117-118`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: sin verificar.

**P-050**
- **Afirmación**: una capacidad sin segundo caso es una hipótesis, no una propiedad (regla de variedad).
- **Cita**: «Por la regla de variedad, una capacidad sin segundo caso es hipótesis.» (`propuesta/07-LO-QUE-FALTA.md:213`); «una capacidad sin segundo caso es una hipótesis, no una propiedad» (`propuesta/03-QUE-ES-REALMENTE.md:248-249`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna; «Declararlo cierra la pregunta sin trabajo; dejarlo abierto la deja envejeciendo.» (`07:213-214`)
- **Estado de la fuente**: sin verificar.

**P-051**
- **Afirmación**: un diagnosticador que conoce la conclusión esperada la confirma, por eso se usaron agentes sin contexto.
- **Cita**: «Eso es deliberado: un diagnosticador que conoce la conclusión esperada la confirma.» (`propuesta/README.md:52-53`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: mecanismo (método).
- **Razón dada**: la misma frase.
- **Estado de la fuente**: sin verificar.

**P-052**
- **Afirmación**: un módulo no se define por el tamaño de su archivo sino por lo que se puede quitar sin que el resto se caiga.
- **Cita**: «un módulo no se define por el tamaño de su archivo, sino por lo que se puede quitar sin que el resto se caiga.» (`propuesta/00-DIAGNOSTICO.md:44-45`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «La fragmentación en archivos diminutos se tomó por modularidad» (`00:43-44`).
- **Estado de la fuente**: sin verificar.

**P-053**
- **Afirmación**: el sistema no está mal construido sino sostenido por atención humana; funciona porque alguien recuerda cómo.
- **Cita**: «el sistema no está mal construido. Está sostenido por atención humana en los siete frentes a la vez. Funciona —1.207 pruebas pasan— porque alguien recuerda cómo funciona.» (`propuesta/00-DIAGNOSTICO.md:26-28`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: hecho de implementación (diagnóstico).
- **Razón dada**: ninguna.
- **Estado de la fuente**: sin verificar.
- **Duda del extractor**: el marco de siete funciones (`BUNDLE.md:37-50`) es un instrumento del agente; no es una afirmación sobre sldb.

**P-054**
- **Afirmación**: lo que cada capa puede importar (orden de dependencia) responde a una pregunta distinta de lo que el sistema sabe hacer (capacidad).
- **Cita**: «Las capas (`contracts/layers.toml`) responden *¿quién puede importar a quién?*» (`propuesta/04-LOS-EJES.md:3-4`); «No sirve para la otra pregunta: **¿qué sabe hacer este sistema?**» (`04:6`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: mecanismo.
- **Razón dada**: «Una capacidad puede estar repartida entre varias capas, y dos cosas en la misma capa pueden no tener nada que ver.» (`04:6-8`)
- **Estado de la fuente**: sin verificar.

**P-055**
- **Afirmación**: cuatro ejes definen al sistema: representación (significado y superficie), contrato, superficie/ast y render.
- **Cita**: «Esos cuatro son 56 archivos. Si se quitara cualquiera, lo que queda no es el mismo sistema.» (`propuesta/04-LOS-EJES.md:270-271`). Fila de representación: «`MeaningNode` + `SurfaceNode` es *la* idea: significado y superficie como dos proyecciones ancladas del mismo objeto» (`04:265`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: sobre el render: «sin esto la representación es un volcado, no un lugar donde trabajar» (`04:268`).
- **Estado de la fuente**: sin verificar.
- **Duda del extractor**: `04` abre con «De los diez ejes» (l.259) pero el documento tiene 24: la sección de identidad viene de la versión 1; no está medida contra los 24 ejes ni contra los 32 de `contracts/layers.toml`.

**P-056**
- **Afirmación**: una unidad viable tiene que absorber su propia variedad: cuando algo cambia dentro, se repara dentro.
- **Cita**: «Una unidad viable tiene que absorber su propia variedad: cuando algo cambia dentro de ella, se repara dentro de ella.» (`propuesta/06-NIVELES-NO-SON-UNIDADES.md:17-18`); «**si esto cambia, ¿se repara aquí dentro?**» (`06:174-175`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «Los seis niveles son orden de dependencia. Las unidades viables son otra cosa.» (`06:6`)
- **Estado de la fuente**: sin verificar.

**P-057**
- **Afirmación**: un criterio verificable de que una unidad existe: su carpeta de pruebas debe poder correr sola y pasar.
- **Cita**: «Un criterio verificable, no una opinión: **`tests/<unidad>/` debe poder correr sola y pasar**, sin cargar las otras unidades.» (`propuesta/06-NIVELES-NO-SON-UNIDADES.md:183-184`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: mecanismo.
- **Razón dada**: «Una unidad no puede ser viable si su verificación vive fuera de ella.» (`06:101-102`)
- **Estado de la fuente**: sin verificar.

**P-058**
- **Afirmación**: una fachada que consume más de lo que aporta no es una unidad extraíble.
- **Cita**: «**Eso no es una unidad: es una fachada.** Compone operaciones sobre lo que otras unidades producen, y no produce nada que otras necesiten.» (`propuesta/06-NIVELES-NO-SON-UNIDADES.md:225-226`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: hecho de implementación / mecanismo.
- **Razón dada**: «no absorbe su propia variedad: cualquier cambio en las unidades de abajo la obliga a cambiar.» (`06:228-229`)
- **Estado de la fuente**: sin verificar.

**P-059**
- **Afirmación**: la CLI debe ser una capa de presentación pura y no manejar lógica de negocio; la lógica va en funciones fachada de otros contextos.
- **Cita**: «The CLI should act as a pure presentation layer. It must not handle business logic (like manual tree rebuilding or hashing steps), delegating entirely to facade functions exposed by other bounded contexts.» (`docs/target_architecture.md:37`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: reemplazado (el documento se declara «historical design proposal»).
- **Duda del extractor**: `propuesta/07:46-48` lo cita como regla de capas («no debe contener lógica que un programa necesite») y encuentra que `cli.main` se importa como biblioteca: la regla sigue en uso aunque su fuente esté reemplazada.

**P-060**
- **Afirmación**: para extraer un subsistema: sin ciclos, con interfaz abstracta explícita y con pruebas aisladas.
- **Cita**: «1. **No Circular Dependencies** ... 2. **Abstract Interface** ... 3. **Standalone Testing:** The subsystem must have its own isolated test suite that does not rely on a global SLDB setup.» (`docs/target_architecture.md:41-44`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-10-03 (git).
- **Tipo**: mecanismo.
- **Razón dada**: ninguna.
- **Estado de la fuente**: reemplazado.

**P-061**
- **Afirmación**: nunca se pierden datos salvo que se pida explícito; borrar algo con dependientes no hace cascada ni se rechaza: los dependientes quedan marcados como sin soporte.
- **Cita**: «Regla de JP (2026-11-26): nunca se pierden datos salvo que se pida explícito, y todo se explicita.» (`desk/drawer/plans/spec-de-producto-de-sldb/README.md:103-104`)
- **Quién lo dice**: dueño (JP, 2026-11-26, según el documento).
- **Fecha**: 2026-11-26.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.

**P-062**
- **Afirmación**: lo que vive suelto fuera de un mecanismo declarado de sldb entra a ese mecanismo y no convive con él; toda transición pertenece a una máquina.
- **Cita**: «Toda transición pertenece a una máquina; las sueltas se migran (JP, 2026-11-26). Y es regla para todo lo que hoy existe fuera: lo que vive suelto afuera de un mecanismo declarado de sldb entra a ese mecanismo, no convive con él.» (`desk/drawer/plans/spec-de-producto-de-sldb/README.md:118-120`)
- **Quién lo dice**: dueño (JP, 2026-11-26, según el documento; la segunda frase no queda clara si es de JP o del agente).
- **Fecha**: 2026-11-26.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.
- **Duda del extractor**: la segunda oración («Y es regla para todo lo que hoy existe fuera») no lleva atribución propia.

**P-063**
- **Afirmación**: todo tipo de nodo y todo tipo de arista admite crear, leer, cambiar y borrar; hay operaciones de otro nivel sobre el store entero; hay una sola lógica de navegación.
- **Cita**: «1. **Todo tipo de nodo y todo tipo de arista admite crear, leer, cambiar y borrar.**» (`desk/drawer/plans/ejes-y-anillos-de-operaciones/README.md:39`); «4. **Hay una sola lógica de navegación**: partir de una dirección, seguir aristas y filtrar con el lenguaje único de predicados» (`README.md:45-46`)
- **Quién lo dice**: dueño (JP, 2026-11-25 y 26, según el encabezado «Los ejes (JP, 2026-11-25 y 26)», l.37; el punto 3 lo marca como «Lectura del agente»).
- **Fecha**: 2026-11-26.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.

**P-064**
- **Afirmación**: los anillos son concéntricos y cada uno usa solo los de adentro: 0 grafo, 1 lo que mantiene el grafo correcto, 2 el store entero, 3 lo compuesto; afuera, las caras (CLI, MCP, HTTP) que no agregan operaciones.
- **Cita**: «Anillos concéntricos. Cada uno usa solo los de adentro.» (`desk/drawer/plans/ejes-y-anillos-de-operaciones/README.md:93`); «Los anillos (lectura del agente; JP la dio por buena el 2026-11-26)» (`README.md:91`)
- **Quién lo dice**: agente; JP la dio por buena el 2026-11-26 (según el documento).
- **Fecha**: 2026-11-26.
- **Tipo**: decisión (lectura aceptada).
- **Razón dada**: explicaría «el desorden de la CLI: sus grupos mezclan anillos» (`README.md:105-106`).
- **Estado de la fuente**: borrador. «Qué va en cada anillo no está cerrado: la tabla es la primera asignación» (`README.md:103`).

**P-065**
- **Afirmación**: las caras (CLI, MCP, HTTP) no agregan operaciones; toda cara de una operación debe tener su operación.
- **Cita**: «Las operaciones se cargan como documentos del store, con la regla de que toda cara tenga su operación.» (`desk/drawer/plans/spec-de-producto-de-sldb/README.md:84-85`)
- **Quién lo dice**: dueño (JP, 2026-11-26, según el documento).
- **Fecha**: 2026-11-26.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.

**P-066**
- **Afirmación**: un ancla es una arista que recuerda el hash de su destino, y entonces anclar es un modo de enlazar y no un grupo aparte.
- **Cita**: «Lectura del agente, sin confirmar: un ancla es una arista que recuerda el hash de su destino, y entonces anclar es un modo de enlazar y no un grupo aparte.» (`desk/drawer/plans/ejes-y-anillos-de-operaciones/README.md:157-158`)
- **Quién lo dice**: agente (marcado sin confirmar).
- **Fecha**: 2026-11-26.
- **Tipo**: pregunta abierta.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.

**P-067**
- **Afirmación**: el store juzga consistencia entre hechos declarados; no es oráculo de verdad, no autentica actores ni produce hechos externos.
- **Cita**: «El store juzga consistencia entre hechos declarados; no es oráculo de verdad.» (`desk/drawer/plans/grafo-operable/brief.md:27`)
- **Quién lo dice**: agente (D7 del dueño, `decisiones.md:13`: «sldb no construye autenticación de actores»; confirmada el 2026-11-04).
- **Fecha**: 2026-11-04 (l.3 del brief).
- **Tipo**: principio candidato.
- **Razón dada**: «Un recibo dice quién lo escribió; probarlo es tarea de git (autor, firma, rama) y de la capa de ejecución» (`brief.md:29`).
- **Estado de la fuente**: sin verificar (`brief.md`); vigente (`decisiones.md`, D7).

**P-068**
- **Afirmación**: los hechos derivados nunca se persisten, se recalculan.
- **Cita**: «**Hecho derivado**: valor calculado por el evaluador a partir de documentos y aristas; nunca se persiste, se recalcula (punto fijo, incremental).» (`desk/drawer/plans/grafo-operable/brief.md:37`); «Nada se persiste del resultado de una regla.» (`grafo-operable/alcance.md:34`)
- **Quién lo dice**: documento (agente; encargo del dueño).
- **Fecha**: 2026-11-04 (brief l.3).
- **Tipo**: decisión.
- **Razón dada**: ninguna explícita.
- **Estado de la fuente**: sin verificar.

**P-069**
- **Afirmación**: los gates de activación de una tarea son bloqueo duro, sin bandera de salto; la vía de escape es especializar tipos de tarea.
- **Cita**: «D2 | Los gates de activación de una tarea son bloqueo duro, sin bandera de salto. La vía de escape es especializar tipos de tarea» (`desk/drawer/plans/grafo-operable/decisiones.md:8`)
- **Quién lo dice**: dueño (2026-11-04, columna «Actor»).
- **Fecha**: 2026-11-04.
- **Tipo**: decisión.
- **Razón dada**: ninguna.
- **Estado de la fuente**: vigente.
- **Duda del extractor**: es una decisión sobre deskops (consumidor), no sobre sldb; se incluye porque está en el plan de sldb.

**P-070**
- **Afirmación**: el lenguaje de reglas es un subconjunto de Datalog estratificado, con mundo cerrado por store, para que kimun pueda adoptar reglas y recibos sin traducirlos.
- **Cita**: «D6 | Semántica del lenguaje de reglas: subconjunto de Datalog estratificado (sin funciones más allá de comparaciones, negación estratificada, mundo cerrado por store), para que kimun pueda adoptar reglas y recibos sin traducirlos.» (`desk/drawer/plans/grafo-operable/decisiones.md:12`)
- **Quién lo dice**: dueño («Pregunta explícita en el chat; respuesta "Sí"», 2026-11-04).
- **Fecha**: 2026-11-04.
- **Tipo**: decisión.
- **Razón dada**: «para que kimun pueda adoptar reglas y recibos sin traducirlos».
- **Estado de la fuente**: vigente.

**P-071**
- **Afirmación**: el motor es dueño de todo el grafo; el criterio para elegir es preparar la llegada de kimun.
- **Cita**: «El motor es dueño de todo el grafo (JP, 2026-11-26).» (`desk/drawer/plans/spec-de-producto-de-sldb/README.md:140`); «El criterio de JP es preparar la llegada de kimun.» (`README.md:141-142`)
- **Quién lo dice**: dueño (JP, 2026-11-26, según el documento).
- **Fecha**: 2026-11-26.
- **Tipo**: decisión.
- **Razón dada**: «preparar la llegada de kimun».
- **Estado de la fuente**: borrador.

**P-072**
- **Afirmación**: sldb puede llegar a escribir código; el spec vale para Markdown y para código; no todo documento necesita modelo; en el corto plazo sldb tiene que poder correr sobre Postgres.
- **Cita**: «sldb puede llegar a escribir código, no solo Markdown: es el caso fácil de lo que ya hace. El spec vale para Markdown y para código.» (`desk/drawer/plans/spec-de-producto-de-sldb/README.md:146-147`); «en el corto plazo sldb tiene que poder correr sobre Postgres.» (`README.md:154-155`)
- **Quién lo dice**: dueño (JP, 2026-11-27, encabezado «8b. Fuentes, hooks, persistencia y motor (JP, 2026-11-27)», l.144).
- **Fecha**: 2026-11-27.
- **Tipo**: decisión / principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.

**P-073**
- **Afirmación**: la automatización va por etapas separadas y cada etapa funciona sin las siguientes: hooks y árbol, alertas, daemon, intermedios deterministas o con modelo, agente bibliotecario.
- **Cita**: «Etapas separadas, en este orden (JP, 2026-11-26)» (`desk/drawer/plans/spec-de-producto-de-sldb/README.md:124`); «cada etapa funciona sin las siguientes» (`README.md:132`)
- **Quién lo dice**: dueño (el orden, JP 2026-11-26); «cada etapa funciona sin las siguientes» es «Lectura» del agente (l.132).
- **Fecha**: 2026-11-26.
- **Tipo**: decisión.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.

**P-074**
- **Afirmación**: sin daemon todo debe seguir funcionando: el daemon es una aceleración, nunca un requisito.
- **Cita**: «Sin daemon todo sigue funcionando (CLI, tests, contenedores de ejecutor): el daemon es una aceleración, nunca un requisito.» (`desk/drawer/plans/grafo-datalog-daemon/alcance.md:36`)
- **Quién lo dice**: documento (agente; plan «execution_authorized: false»).
- **Fecha**: 2026-11-24.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.

**P-075**
- **Afirmación**: paridad antes que mejora: un nodo que sustituye un camino deja los goldens idénticos.
- **Cita**: «Paridad antes que mejora: un nodo que sustituye un camino deja los goldens de `graph`, `edges` y `where` identicos.» (`desk/drawer/plans/grafo-datalog-daemon/alcance.md:35`)
- **Quién lo dice**: documento (agente).
- **Fecha**: 2026-11-24.
- **Tipo**: mecanismo.
- **Razón dada**: ninguna.
- **Estado de la fuente**: borrador.

**P-076**
- **Afirmación**: sldb conserva el mecanismo de notaciones; el contenido pasa a specIR; pron se archiva; una sola taxonomía de comandos servida por fastmcp; las interfaces son editores bajo un contrato.
- **Cita**: «`mechanism-in-sldb-content-in-specir.md`: sldb conserva el mecanismo de notaciones; el contenido pasa a specIR.» (`desk/drawer/plans/pedidos-de-specir-y-graph-ui/README.md:5-6`)
- **Quién lo dice**: documento (agente; remite a cuatro ADR del 2026-11-25 que no se leyeron).
- **Fecha**: 2026-11-25.
- **Tipo**: decisión.
- **Razón dada**: ninguna aquí (las razones están en los ADR, fuera del alcance).
- **Estado de la fuente**: vigente.

**P-077**
- **Afirmación**: la superficie es un contrato de editores: texto y grafo son dos casos del mismo contrato (vista, borrador, máquina de guardado XState; proponer, aplicar, deshacer).
- **Cita**: «CONTRATO DE EDITOR (surface) ... caso 1: editor de TEXTO     caso 2: editor de GRAFO ... vista ──► borrador ──► máquina de guardado (XState) / editar → validar → aplicar» (`desk/drawer/plans/superficie-como-contrato-de-editores/README.md:22-28`)
- **Quién lo dice**: documento (agente).
- **Fecha**: 2026-11-25.
- **Tipo**: decisión.
- **Razón dada**: ninguna aquí (en `docs/architecture/surface-is-an-editor-contract.md`, fuera de alcance).
- **Estado de la fuente**: vigente.

**P-078**
- **Afirmación**: no existe superficie pública definida: hay 586 archivos que son API de hecho; la superficie real es lo que los consumidores ya importan.
- **Cita**: «**No hay superficie pública: hay 586 archivos que son API de hecho.**» (`propuesta/07-LO-QUE-FALTA.md:42`); «hay que **leer la que los consumidores ya construyeron** y declararla» (`propuesta/08-LA-SUPERFICIE.md:6-8`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: hecho de implementación / mecanismo.
- **Razón dada**: «Cualquier reorganización de unidades rompe deskops, y nada lo detectaría hasta que alguien lo ejecute.» (`07:42-43`)
- **Estado de la fuente**: sin verificar.

**P-079**
- **Afirmación**: lo que un consumidor importa de `store.io` es una operación de lectura que debería estar en la superficie; el contrato de superficie debe promover, no prohibir.
- **Cita**: «Eso no es acoplamiento indebido: es una **operación de lectura que debería estar en la superficie y no está**. El consumidor bajó a buscarla donde vivía porque no había puerta.» (`propuesta/07-LO-QUE-FALTA.md:276-278`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: decisión (propuesta).
- **Razón dada**: «El consumidor bajó a buscarla donde vivía porque no había puerta.»
- **Estado de la fuente**: sin verificar.

**P-080**
- **Afirmación**: `adaptadores` son dos ramas (Python y interfaz) que comparten un contrato de salida (`planned_document`), no código de extracción; un adaptador nuevo se repara dentro de `adaptadores`.
- **Cita**: «Las dos ramas no comparten código de extracción: comparten el **contrato de salida**.» (`propuesta/09-DUDAS-CERRADAS.md:151-152`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: hecho de implementación.
- **Razón dada**: «Si mañana se agrega un adaptador de otro lenguaje, se repara **dentro de `adaptadores`**: implementa el contrato y nada más cambia.» (`09:165-166`)
- **Estado de la fuente**: sin verificar.

**P-081**
- **Afirmación**: persistencia no absorbe cambios de formato porque no hay versión del formato de almacenamiento; la compatibilidad vive en comentarios de código.
- **Cita**: «`layout_version` en el índice de almacén es el diseño mínimo, y no está en ninguna fase del plan.» (`propuesta/09-DUDAS-CERRADAS.md:212-213`); «Esa es una regla de compatibilidad de formato que vive en comentarios, no en el formato.» (`09:208-209`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: hecho de implementación / pregunta abierta.
- **Razón dada**: «absent is unknown, never no-fields» vive «en dos comentarios de código» (`09:205-206`).
- **Estado de la fuente**: sin verificar (comprobado hoy: `grep -rn layout_version src/sldb` no devuelve nada).

**P-082**
- **Afirmación**: «Markdown es la única superficie reversible» o «la abstracción quedó corta»: es una decisión abierta sobre `BaseASTHandler`.
- **Cita**: «¿`BaseASTHandler` es la abstracción correcta, si las tres superficies que se agregaron después no la usaron?» (`propuesta/09-DUDAS-CERRADAS.md:232-233`); «La primera me parece más probable por la asimetría de reversibilidad, pero es una lectura, no un hallazgo.» (`09:242`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: pregunta abierta.
- **Razón dada**: «Las derivadas no son reversibles —no se reconstruye un `.py` desde un `PythonSymbolDoc`—» (`09:238-239`).
- **Estado de la fuente**: sin verificar.

**P-083**
- **Afirmación**: dos lenguajes de consulta para la misma intención (`query_engine` y `graph/language`) deberían ser uno solo.
- **Cita**: «**Qué diseñar**: un solo lenguaje de condiciones, y en qué unidad vive.» (`propuesta/07-LO-QUE-FALTA.md:201`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: pregunta abierta.
- **Razón dada**: «Si `persistencia` y `grafo` se separan, cada una se lleva su lenguaje y la divergencia se vuelve permanente.» (`07:198-199`)
- **Estado de la fuente**: sin verificar.
- **Duda del extractor**: `desk/drawer/plans/grafo-operable/brief.md:17` ya propone «Un lenguaje de predicados único en sldb»: la pregunta tiene respuesta posterior en un plan entregado.

**P-084**
- **Afirmación**: el producto debe ser genérico y no nombrar nada de este repositorio; los dos cruces conocidos hacen que «el producto es genérico» sea aspiracional.
- **Cita**: «genérico; no puede nombrar nada de este repositorio» (`propuesta/02-QUE-ES-ESTE-REPO.md:178`); «Mientras existan, «el producto es genérico» es **aspiracional**.» (`propuesta/03-QUE-ES-REALMENTE.md:237-238`)
- **Quién lo dice**: agente.
- **Fecha**: 2026-10-03 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «un paquete genérico que menciona `knowledge/` o `desk/` dejó de ser genérico.» (`03:223-224`)
- **Estado de la fuente**: reemplazado (la cita de `02`) / vigente (la de `03`).

**P-085**
- **Afirmación**: el trabajo de grafo avanzado (OWL, energía, contexto) no va en sldb; sldb solo tiene capacidades mínimas de grafo.
- **Cita**: «**sldb gets MINIMAL graph capabilities. kg_db does FULL reasoning.**» (`docs/requests/sldb-knowledge-graph-integration.md:44`)
- **Quién lo dice**: documento (pedido de funcionalidad, `assigned_to: sldb-team`; autor no firmado).
- **Fecha**: 2026-04-22 (campo `created`).
- **Tipo**: decisión (propuesta).
- **Razón dada**: ninguna más que «Complementary, not contradictory».
- **Estado de la fuente**: sin verificar.

**P-086**
- **Afirmación**: SLDB desarma texto en proposiciones sin ruido de estructura; un `#` en medio de un campo es una declaración que falta en el modelo.
- **Cita**: «SLDB desarma texto en proposiciones, sin ruido de estructura ni gramática: es el paso previo a un grafo de conocimiento. **Un `#` en medio de un field es una declaración que falta en el modelo**, no prosa.» (`docs/requests/structural-noise-detection.md:7-9`)
- **Quién lo dice**: documento (pedido originado en una KB; autor no firmado).
- **Fecha**: 2026-09-29 (git).
- **Tipo**: principio candidato.
- **Razón dada**: «Hoy eso entra al store sin resistencia y se detecta tarde, como una advertencia que pierde información.» (`structural-noise-detection.md:11-12`)
- **Estado de la fuente**: sin verificar.

**P-087**
- **Afirmación**: una alerta nunca es silenciosa; un exit distinto de 0 siempre lleva `ok: false`.
- **Cita**: «una alerta nunca es silenciosa» (`docs/cli-envelope.md:25-27`); «Un exit distinto de 0 siempre va con `ok: false`» (`cli-envelope.md:23`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-10-20 (git; l.3: 2026-10-19).
- **Tipo**: decisión / mecanismo.
- **Razón dada**: ninguna (remite a `architecture/provenance.md`, fuera de alcance).
- **Estado de la fuente**: vigente.

**P-088**
- **Afirmación**: los campos de un registro regenerable los posee quien los deriva; los campos de autor se conservan y las explicaciones nuevas se marcan «Not documented.» en vez de inferirse.
- **Cita**: «New explanations are marked `Not documented.` rather than inferred from option names.» (`docs/self-documentation.md:69`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-11-04 (git).
- **Tipo**: decisión.
- **Razón dada**: ninguna; la tabla de propiedad (`self-documentation.md:63-67`) reparte campos entre parser y autor.
- **Estado de la fuente**: vigente.

**P-089**
- **Afirmación**: un hash de contrato es una huella de hechos, no una afirmación de que se haya analizado la lógica.
- **Cita**: «This is a fingerprint of parser facts, not a claim that handler logic was analyzed.» (`docs/self-documentation.md:71`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-11-04 (git).
- **Tipo**: principio candidato (qué garantiza y qué no).
- **Razón dada**: ninguna.
- **Estado de la fuente**: vigente.

**P-090**
- **Afirmación**: una lectura (consulta) nunca reconcilia el catálogo; la reconciliación es explícita.
- **Cita**: «It is intentionally never performed by a read/query command.» (`docs/self-documentation.md:49`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-11-04 (git).
- **Tipo**: decisión.
- **Razón dada**: ninguna.
- **Estado de la fuente**: vigente.

**P-091**
- **Afirmación**: el contrato propuesto de descubrimiento: la selección explícita elige el store; si no, el store envolvente más cercano; las operaciones relativas usan su raíz de proyecto.
- **Cita**: «Proposed contract for review, not implemented here: explicit store selection chooses the active target; otherwise the nearest enclosing store does. All project-relative operations use its project root.» (`docs/documentation-review.md:42`)
- **Quién lo dice**: documento (autor no firmado).
- **Fecha**: 2026-09-13 (l.3).
- **Tipo**: pregunta abierta / decisión propuesta.
- **Razón dada**: ninguna.
- **Estado de la fuente**: vigente.

## Contradicciones vistas

1. **Identidad: Markdown o no.** `propuesta/02-QUE-ES-ESTE-REPO.md:90-92` («Una biblioteca que convierte Markdown estructurado en objetos validados y de vuelta») contra `propuesta/03-QUE-ES-REALMENTE.md:163` («un sistema para representar cualquier cosa con estructura derivable de forma determinista»). `03` declara el reemplazo (l.1-5). También `propuesta/BUNDLE.md:11-12` y `docs/faq.md:302` («it owns structured Markdown contracts») usan la versión vieja.
2. **`selfdoc`: autoaplicación o producto.** `02:180` lo pone en «autoaplicación» («puede nombrar el repositorio; no puede entrar al producto») y `03:199-201` en «producto». `contracts/identity.toml` mantiene hoy listas «derived_surfaces» y «vocabulary» en el producto (`identity.toml:73-74`), coherente con `03`.
3. **El núcleo: ¿indivisible o divisible?** `propuesta/06:36` («núcleo ... sí — indivisible») y `06:121` contra `propuesta/09:81-83` («el núcleo es divisible cortando **4 aristas de peso total 6**, no una») y `09:90`: «Esto corrige `06`».
4. **Número de proyectos acoplados.** `propuesta/07:16` («**Cuatro proyectos del ecosistema ya dependen de `sldb`**») y la tabla de cinco consumidores (l.19-25) contra `propuesta/07:245-246` («**«4 consumidores» → «2»**») y `09:107-108`.
5. **`enlaces`: accesorio o capacidad sin superficie.** `propuesta/04:287-289` («`enlaces` (7) y `semántica` (4) son chicos ... Podrían plegarse») contra `propuesta/07:299-304` («Lo descarté como unidad por tamaño y era mal criterio»). `ejes-y-anillos.../README.md:135` repite que `tools/check_axes.py --units` marca `links` como «capacidad sin superficie».
6. **Cantidad de ejes.** `propuesta/04:22` («24 ejes y 425 archivos») y `propuesta/04:259` («De los diez ejes») dentro del mismo archivo; `contracts/layers.toml` tiene 32 campos `does`; `propuesta/README.md:14` dice 24.
7. **Número de fases abiertas.** `propuesta/README.md:137-139` («**Una** decisión, y no es una duda») contra `propuesta/07:248-249` («Cinco de once son diseño, cuatro son trabajo, **una** es decisión tuya, uno está hecho»): coinciden en «una» pero no en qué es el resto.
8. **Journal / bitácora.** `propuesta/04:80` («bitácora ... una entrada encadenada por hash por escritura») y `docs/surface/PROPUESTA-SUPERFICIE.md:58` («Journal con cadena de hashes verificable | existe») contra `docs/versionado-y-colaboracion.md:35-40` («Journal: retirado el 2026-11-04»).
9. **Dueño de la lógica de grafo.** `docs/requests/sldb-knowledge-graph-integration.md:44` («sldb gets MINIMAL graph capabilities. kg_db does FULL reasoning») contra `desk/drawer/plans/spec-de-producto-de-sldb/README.md:140` («El motor es dueño de todo el grafo (JP, 2026-11-26)») y `grafo-operable/brief.md:17` (lenguaje de predicados con cuantificadores y Datalog estratificado dentro de sldb).
10. **Qué documentos se rastrean y qué aristas de código emite sldb.** `docs/faq.md:322` («SLDB should not emit ... source-code dependency edges as part of that semantic truth») contra `propuesta/03:54-55` (1.279 documentos salen de `ast.parse`) y `ejes-y-anillos.../README.md:101` (anillo 3: «lectura de código, grafo de proyecto, selfdoc»).
11. **El store y la fuente de verdad.** `docs/faq.md:22` («it does not become the canonical source-of-truth for the document text») y `docs/addressability_model.md:3` («The Markdown stays canonical») contra `spec-de-producto-de-sldb/README.md:48-50` («sldb no guarda las fuentes: guarda lo que sigue de ellas»). No son incompatibles pero no dicen lo mismo: uno habla del texto, el otro de qué guarda el store en general. Duda del extractor.
12. **Formato de la identidad de exportación.** `docs/export_provenance_contract.md:10` (`doc.MyModel.MyDocument`) contra `docs/addressability_model.md:119` (`sldb://document/<Model>:<doc>`) y `direccion-unica.../README.md:24` (D3: la dirección estructural «reemplaza a `sldb://`»). Tres formatos en tres documentos.
13. **Quién lleva la lógica de las operaciones del desk.** `docs/opsys/primitives/README.md` y `docs/opsys/bridge_primitives/README.md` están en `sldb/docs/`; `docs/workspaces.md:11` y `docs/opsys/how_to_report/README.md` dicen que la guía canónica de ese dominio está en `deskops`. Los tres opsys más grandes no tienen nota de traslado.
14. **Estado de `grafo-operable`.** `desk/drawer/plans/grafo-operable/brief.md:3` y `cierre.md:17` («`reviewed_pending_promotion`») contra `desk/drawer/plans/grafo-operable/dag.yaml` (`status: delivered`).
15. **Comando `sldb serve`.** `propuesta/01-PROPUESTA.md:237-238` («`sldb serve` se documenta y no existe») contra `docs/versionado-y-colaboracion.md:7-14` (describe sus rutas, estado 2026-09-21) y `src/sldb/cli/serve/` (existe). Falso hoy.
16. **Cuántas superficies tiene un texto.** `docs/surface/sldb_surface.md:3` («tres superficies de representación»: superficie, significado y topología) contra `propuesta/03:165-167` (dos: autorada y derivada) y `propuesta/03:57-65` (`MeaningNode` y `SurfaceNode`). La palabra «superficie» tiene al menos tres sentidos en estos documentos; duda del extractor.
17. **Worktrees.** `docs/handoff-2026-10-17.md:14-15` («El usuario pidió explícitamente: **todo en main, sin worktrees**») contra `/home/jp/.claude/CLAUDE.md` (sección Worktrees, fuera de este grupo), que hoy manda un worktree por trabajo. Anotado solo porque el handoff lo presenta como petición del usuario.

## Lo que no leí

- `propuesta/04-LOS-EJES.md` líneas 120-225 y 293-369 (el detalle de los ejes del acoplamiento y la sección «La frontera que este mapa sugiere»): leído por búsqueda de palabras y por la parte de identidad (257-300).
- `propuesta/05-EL-DAG.md` y `propuesta/08-LA-SUPERFICIE.md`: leídos las primeras 60-70 líneas; los dibujos de niveles y la lista de símbolos por consumidor no se revisaron.
- `propuesta/01-PROPUESTA.md` líneas 1-26 leídas y 120-343 leídas; las fases 3-6 resumidas por encabezados.
- `propuesta/diag-s1-s2.md`, `diag-s3-s3s.md`, `diag-s4-s5.md`, `diag-a-salud.md`: solo veredictos y primeras 14 líneas de cada uno, más una búsqueda por «S5» e «identidad». Son informes crudos con evidencia numérica; sin fichas. `propuesta/evidencia/*.json` no se abrió: ningún documento citado en una ficha lo requería.
- `propuesta/BUNDLE.md`: líneas 1-50 de 128.
- `docs/architecture_map.md`: solo cabecera (718 líneas).
- `docs/faq.md`: encabezados y las secciones citadas; `docs/user-manual.md`: §1 y un fragmento de §2 (867 líneas); `docs/versionado-y-colaboracion.md`: primeras ~135 líneas y un búsqueda de encabezados; `docs/documentation-review.md` y `docs/self-documentation.md`: parcialmente (líneas truncadas por ancho).
- `docs/sldb_ast_architecture.spec.yaml`: primeras 40 líneas de 4.354 (nodos generados).
- `docs/surface/PROPUESTA-SUPERFICIE.md` (626 líneas): leídas §1-3 y las reglas §9, §15.1, §17.2 y §18 por búsqueda; el resto de las vistas y fases no. `docs/surface/OPERACIONALIZACION-VISTAS.md`: primeras 25 líneas. `docs/surface/tasks/T1..T10`: no leídos. Los tres `.html` de `docs/surface/` y `ejemplo-atomos/` no corresponden al alcance (md).
- `docs/requests/`: `anchoring-surface-proposal.md` y `anchoring-surface.yml` solo cabecera; `sldb-knowledge-graph-integration.md` (479 líneas) solo líneas 14-60; `sldb-ontology-feature-request.md` líneas 14-40; `model-path-not-portable.md` líneas 14-40; `sldb-pandoc-fenced-div-support.md` y `sldb-postulator-integration-guide.md` solo front matter.
- `docs/opsys/primitives/README.md` (937 líneas), `bridge_primitives` (315) y `cli_grammar` (371): solo las primeras líneas; no se extrajo ninguna ficha porque describen el sistema operativo del desk, no sldb.
- `docs/ui-workbench/MANUAL_DE_USUARIO_Y_ESPECIFICACION_UI.md`: líneas 1-25 y una búsqueda; no se abrió `screens/`.
- `desk/drawer/plans/grafo-operable/`: `reviews/` y `context_review.py` no leídos; `context-review-guide.md` solo cabecera. `grafo-datalog-daemon/poc/` no leído. Los `dag.yaml` solo se leyeron por su estado.
- Los ADR de `docs/architecture/` que estos planes citan (`one-address-grammar-two-spaces.md`, `surface-is-an-editor-contract.md`, `mechanism-in-sldb-content-in-specir.md`, `pron-is-archived.md`, `one-command-taxonomy-served-by-fastmcp.md`, `provenance.md`, `journal-authority.md`) están fuera de mi alcance y no se leyeron.
