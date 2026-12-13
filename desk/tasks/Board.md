---
sldb:
  by: agent
  at: '2026-12-13T06:00:58Z'
  authority: generated
  via: save_document_payload
# board-xxx
id: board-sldb-desk
# Affected workspace or domain
scope: sldb-local-desk
# List of task-xxx paths
tasks:
- desk/tasks/task-diseño-set-bootstrap-de-modelos-tras-la-convergencia-átomo-field.md
- desk/tasks/task-diseño-jerarquía-de-modelos-de-evidencia-family-o-herencia.md
- desk/tasks/task-apply-batch-aristas-validadas-antes-de-escribir-alertas-on-write-en-batchreport-rules-check-sobre-re.md
- desk/tasks/task-sldb-escucha-suscripciones-y-stream-de-eventos-de-escritura-inbox-20261114-115028.md
- desk/tasks/task-tarea-0-del-spec-mapear-a-sldb-la-wiki-del-spec-de-producto-de-sldb.md
- desk/tasks/task-la-cli-expone-solo-las-operaciones-de-la-taxonomia-se-retiran-los-alias-los-grupos-legacy-y-lo-que-o.md
- desk/tasks/task-redisenar-los-comandos-de-sldb-aplicando-la-metodologia-primitivas-con-payload-json-code-mode-y-oper.md
- desk/tasks/task-disenar-el-modelo-semantico-del-grafo-ontologia-en-el-kernel-previa-a-los-plugins-y-como-se-implemen.md
- desk/tasks/task-decidir-si-un-enlace-del-texto-destino-es-una-arista-del-grafo-y-que-el-indice-lo-refleje.md
- desk/tasks/task-un-worktree-de-un-repo-con-sldb-fuera-de-git-resuelve-el-store-del-checkout-principal-por-la-api-y-l.md
- desk/tasks/task-los-facts-de-django-resuelven-el-destino-simbolico-de-foreignkey-onetoone-y-manytomany-o-lo-marcan-n.md
- desk/tasks/task-la-vista-resuelta-de-un-spec-trae-la-direction-que-declara-el-spec-por-encima-de-la-de-la-notacion.md
- desk/tasks/task-docs-create-y-fields-update-no-dejan-marcadores-crudos-ni-filas-basura-con-campos-none-listas-vacias.md
# List of pill-xxx paths
pills:
- desk/contexts/pill-keep-sldb-cli-output-tied-to-document-contracts.md
- desk/contexts/pill-keep-sldb-generic-and-move-workflow-behavior-toward-deskops.md
- desk/contexts/pill-keep-template-markers-reversible-at-the-document-boundary.md
- desk/contexts/pill-model-registration-must-be-queryable.md
- desk/contexts/pill-put-a-small-onboarding-surface-before-the-deep-system.md
- desk/contexts/pill-sldb-cli-errors-must-stay-actionable-and-machine-safe.md
- desk/contexts/pill-store-health-is-owned-by-sldb.md
- desk/contexts/pill-stores-init-must-be-idempotent-and-fail-safely.md
- desk/contexts/pill-keep-the-text-layer-and-the-graph-layer-separate-inside-sldb.md
- desk/contexts/pill-context-pills-carry-reasoning-not-a-copy-of-code-or-docs.md
# List of ritual-xxx paths
rituals:
- desk/rituals/execution.md
- desk/rituals/testing.md
- desk/rituals/closeout.md
- desk/rituals/phase.md
# DAG phases: id, tasks, integration
phases: []
# e.g., system:sldb
tags:
- system:sldb
- system:deskops
- topic:routing
---

# Desk Board

## Purpose

_Explain what this board routes and why it exists._

Enruta las tasks activas del desk local de sldb, las pills que las acompañan y los rituales del ciclo de vida.

## Notes

_Add short operational notes about the current routed set._

Activa: task-congelar-journal-autoridad-arbol (diseño, en borrador). La auditoría de documentación de septiembre de 2026 está cerrada: autodocumentación (aca36681), contexto del store y federación (f16688d0), y ownership de AST y secciones (closeout del 2026-10-18). El trabajo diferido vive en desk/drawer/; lo que espera decisión del dueño está en las notas abiertas del inbox.

## Task Details

_Generated from the task references above._

- Diseño: set bootstrap de modelos tras la convergencia átomo/field [draft] - Un documento de decisión en docs/ (SpecDoc o PlanDoc trackeado) que evalúe la propuesta de siete modelos, diga qué se adopta, qué no y por qué, con ejemplos de cada modelo sobre documentos reales del store.
- Diseño: jerarquía de modelos de evidencia (__family__ o herencia) [draft] - Un documento de decisión en docs/ que compare __family__ vs herencia de clases para los modelos de evidencia, con la recomendación y sus consecuencias para deskops (RunDoc, materializaciones, closeout_evidence).
- apply_batch: aristas validadas antes de escribir, alertas on_write en BatchReport, rules_check sobre RelationDoc y via/authority (inbox 20261115-022655) [draft] - Cerrar los cuatro puntos del pedido.
- sldb escucha: suscripciones y stream de eventos de escritura (inbox 20261114-115028) [draft] - Decidir la forma antes de implementar y dejar la implementación como tareas.
- Tarea 0 del spec: mapear a SLDB la wiki del spec de producto de sldb [draft] - Cada página de la wiki del spec (objeto, operación, mecanismo, plugin, decisión, abierto) tiene dicho con qué modelo, qué aristas y qué procedencia queda como documento del store de sldb, para que la wiki pase a generarse desde el store.
- La CLI expone solo las operaciones de la taxonomía: se retiran los alias, los grupos legacy y lo que otra operación ya hace [draft] - Cada comando hoja de la CLI corresponde a una fila de docs/architecture/command-taxonomy.md con su nombre canónico; lo marcado para reemplazo ya no existe y cada consumidor del workspace que lo usaba llama a la operación que lo reemplaza.
- Rediseñar los comandos de sldb aplicando la metodología: primitivas con payload JSON, code mode, y operación y búsqueda aparte [draft] - Un catálogo de operaciones primitivas aprobado por JP, con su ficha de contrato cada una, válido para sldb y para kimun, más las listas de lo que sale de la CLI y las recetas de composición.
- Diseñar el modelo semántico del grafo (ontología en el kernel, previa a los plugins) y cómo se implementa en kimun [draft] - Un diseño escrito de cómo el kernel declara, comprueba y consulta el modelo semántico del grafo, visto sobre el código de kimun, listo para comparar con el diseño independiente del agente de kimun.
- Decidir si un enlace del texto ([[destino]]) es una arista del grafo, y que el índice lo refleje [draft] - Una decisión escrita de JP sobre si [[destino]], [predicado:: [[destino]]] e ![[doc]] son aristas; si lo son, el índice de aristas los incluye con su predicado; si no, queda escrito dónde viven y quién los consume.
- Un worktree de un repo con .sldb fuera de git resuelve el store del checkout principal por la API y la CLI [draft] - Que sldb resuelva el store de un git worktree que no tiene .sldb propio (repos que ignoran .sldb, como MEPU), en vez de subir a buscar el de una carpeta superior o fallar.
- Los facts de Django resuelven el destino simbólico de ForeignKey, OneToOne y ManyToMany o lo marcan no resuelto [draft] - Que el fact de un campo relacional de Django traiga el destino resuelto a una clase extraída cuando se pueda (texto app.Model, referencia directa, settings.AUTH_USER_MODEL con su valor literal en settings) o lo marque como no resuelto.
- La vista resuelta de un spec trae la direction que declara el spec por encima de la de la notación [draft] - Que resolve_view lleve data.direction del spec cuando existe, por encima de la dirección del layout de la notación.
- docs create y fields update no dejan marcadores crudos ni filas basura con campos None, listas vacías o dicts tipados [draft] - Que el render y la extracción de sldb manejen bien los casos de la wiki de negocio: rev en None, optrev en None que luego se vuelve a poner por dirección, tabla con lista vacía y dict cuyo tipo es un BaseModel.
