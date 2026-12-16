# Modelo semántico del grafo (ontología en el kernel): propuesta para JP

Estado: **aprobada por JP el 2026-12-14** (revisión en plannotator, sin anotaciones): se adopta la
recomendación de cada punto «Pendiente de JP». Sin implementar todavía; destraba el rediseño de
comandos de sldb.
Base verificada: sldb `origin/main@fd810e895`; kimun (solo lectura, congelado)
en `~/proyectos/kimun @ e77f39a1`. No se cambia ningún modelo ni código.

Relación con el diseño previo: el diseño de sldb ya existe en
[`../spec/mecanismos/modelo-semantico.md`](../spec/mecanismos/modelo-semantico.md)
(2026-11-30, commit `4f0433fd9`) y su comparación con el de kimun en
[`../spec/mecanismos/modelo-semantico-comparacion.md`](../spec/mecanismos/modelo-semantico-comparacion.md);
`docs/spec/principios/fundamentos.md:60-68` y `docs/spec/estructuras.md` (§«Ontología»)
ya lo registran como propuesta sin aprobar. Este documento **no lo reemplaza**: lo
re-verifica contra las bases obligatorias de esta corrida (varias posteriores a
2026-11-30: el manual de estándares de kimun del 2026-12-03 y la proyección SHACL
ya implementada), corrige lo que la comparación ya había corregido, y deja cada
decisión abierta marcada como «Pendiente de JP» con opciones y recomendación.
Donde este documento y el de `docs/spec/mecanismos/modelo-semantico.md` discrepen,
vale este en lo factual (qué existe hoy en kimun), y el de spec en lo normativo
del spec; la discrepancia se nombra en §9.

Regla de JP aplicada en todo el documento: usar estándares existentes (W3C)
antes de inventar — `kimun/docs/v2/17-estandares.md` de kimun (§6: cómo se agrega un
estándar) es el manual de esa regla.

Formato por decisión (§3–§8): qué pieza existente (sldb, kimun o estándar) la
cubre, qué falta, y una frase de por qué. Lo que necesita decisión de JP va
marcado «Pendiente de JP».

## 1. Vocabulario de base que acompaña al kernel

Verificado hoy en kimun: 22 fuentes en `kimun/resources/kimun/vocab/sources.edn`
(rdf, rdfs, owl, skos, dcterms, dc, foaf, prov, time, org, dcat, odrl, qudt,
sioc, geo, vcard, vann, schema, sh, scxml declarado a mano, oa), compiladas una
vez con `kimun vocab compile` a `kimun/resources/kimun/vocab/<p>.clj` y a paquetes en
`kimun/resources/kimun/vocab/packages/<p>/pkg.edn`. Cada `.clj` trae IRI, fuente,
sha256 de la fuente y `:how :observed` en la cabecera del `ns` (p. ej.
`kimun/resources/kimun/vocab/skos.clj`, `vocab/prov.clj`, `vocab/sh.clj`).

| Decisión | Pieza existente que la cubre | Qué falta | Por qué (una frase) |
|---|---|---|---|
| Vocabulario = contenido compilado y versionado, no lectura en cada carga | `sources.edn` (url + sha256 por vocabulario) + `vocab/*.clj` compilados; manual `kimun/docs/v2/17-estandares.md` §1 y §6 | Que el kernel de sldb declare cuál subconjunto es «de base» obligatorio y cuál es opt-in por plugin | El sha256 por fuente hace detectable que el estándar cambió, sin pagar una lectura Turtle por arranque. |

**Decidido por JP (2026-12-14), se adopta la recomendación — qué entra como base obligatoria.**
Opciones: (a) mínimo RDF/RDFS/OWL/SKOS/SHACL/PROV-O; (b) mínimo + Dublin Core
Terms y OWL-Time; (c) los 22 compilados.
Recomendación: (b) — es lo que ya usan identidad, procedencia, etiquetas y
fechas; el resto queda disponible como paquete opt-in, que es lo que
`17-estandares.md` ya distingue como «compilado» vs «en uso».

## 2. Hechos: la proposición ya es el triple

| Decisión | Pieza existente | Qué falta | Por qué |
|---|---|---|---|
| No se mete un motor RDF en el kernel: `(R A B)` es la tripleta RDF 1.1 | kimun: proposición con `:how`/`:by`/`:at` (`kimun.kernel.graph.db`, citado en el diseño de spec); `17-estandares.md` §1 fila RDF 1.1 «en uso» | Nada en el kernel; falta la forma de reificación acordada (RDF-star / `prop:<id>`) para proposiciones sobre proposiciones en el borde | Ya es un triple con autor y forma de saberse: meter otro almacén serían dos grafos y dos lenguajes. |
| Turtle/TriG/N-Quads como proyección de borde, no como almacén | `lib/rdf/turtle.cljc` y `lib/rdf/engine.cljc` en kimun (`17-estandares.md` §1) | Que sldb declare su proyección (qué conserva: autoría vía PROV-O aparte) y su comprobación de vuelta | La proyección declara reglas y se comprueba volviendo, como toda proyección de sldb. |

## 3. Declarar clases, propiedades y equivalencias

Los 22 vocabularios ya traen los términos con sus nombres estándar
(`rdfs/subClassOf`, `rdfs/domain`, `rdfs/range`, `rdfs/subPropertyOf` en
`vocab/rdfs.clj`; `owl/inverseOf`, `owl/sameAs` en `vocab/owl.clj`;
`skos/broader`, `skos:exactMatch`, `skos:closeMatch` en `vocab/skos.clj`).

| Decisión | Pieza existente | Qué falta | Por qué |
|---|---|---|---|
| Los nombres del modelo son los del estándar; la gramática es Clojure | Términos ya compilados en `vocab/{rdfs,owl,skos}.clj` | Nada de vocabulario; falta la lista cerrada de qué términos el kernel *entiende* (deriva/comprueba) vs solo *conserva* | JP ya lo decidió así frente al diseño de spec (que inventaba once nombres `onto/*`): comparar con el de kimun lo dejó corregido. |
| Contexto = prefijo = espacio de nombres con un IRI | Cabecera `:iri` de cada `vocab/*.clj`; `lib/rdf/iri.cljc` en kimun (`17-estandares.md` §3) | Que un plugin declare su IRI base una vez (sldb hoy no tiene ese campo) | `prov/wasAttributedTo` y `prov:wasAttributedTo` son el mismo nombre: sin dialecto propio. |
| Derivar: subclase/subpropiedad transitivas, inversa, `sameAs` como equivalencia | Datalog interno `kernel/query/datalog.cljc`; OWL 2 razonado con `owlrl` en `lib/rdf/reason.cljc` (`17-estandares.md` §1–2) | Acotar qué axiomas OWL entran en el Anillo 0 (Datalog) y cuáles solo en el adaptador Python | Lo derivado es `:calculated`, sin autoridad: se puede rehacer y no crea hechos. |

**Decidido por JP (2026-12-14), se adopta la recomendación — alcance OWL/SHACL que el kernel entiende.**
Opciones: (a) subconjunto mínimo tipo «once relaciones» del diseño de spec,
ampliable por caso real; (b) todo lo que los vocabularios traen, con nodos
anónimos y colecciones; (c) intermedio: se *conserva y exporta* todo, el kernel
solo *entiende* un subconjunto.
Recomendación: (c) — importar un vocabulario no debe perder nada (ida y vuelta
comprobable), pero derivar/comprobar con todo OWL antes de medir el costo es
exactamente el riesgo que el subconjunto evita. Contrastar con la decisión
equivalente ya tomada en la comparación de spec §4.

**Decidido por JP (2026-12-14), se adopta la recomendación — `rdfs:domain`/`rdfs:range`: ¿deducen o solo comprueban?**
Opciones: (a) deducen la clase del que usa la relación (semántica RDFS;
`schema.org` lo dice como «puede»: `domainIncludes`); (b) solo comprueban y el
incumplimiento es un hallazgo (SHACL); (c) ambos, distinguiendo `domain`
(deduce) de `sh:targetClass` (comprueba).
Recomendación: (b) para el kernel propio — un error de tipeo no debe *crear*
una clase en vez de dar un aviso; la deducción queda para vocabulario importado
donde el estándar manda. Es la diferencia real nº 1 de la comparación de spec.

## 4. Comprobar: SHACL, y qué pasa con `RuleDoc`

| Decisión | Pieza existente | Qué falta | Por qué |
|---|---|---|---|
| La forma de una clase (campos, cardinalidad, tipo, patrón, valores) es una forma SHACL | kimun: `lib/rdf/shapes.cljc`; `lib/models/projection.cljc:113` `fields-from-shape` lee `sh/property`, `sh/path`, `sh/minCount`, `sh/maxCount`, `sh/datatype`, `sh/class`, `sh/nodeKind`, `sh/pattern`, `sh/in` de un `sh:NodeShape` | Nada para el caso «forma sobre el grafo»; falta decidir si la forma sobre el *texto anclado* es la misma cosa (ver §5) | Patrón y cardinalidad ya comparten lenguaje en SHACL Core: inventar otro sería el dialecto que el manual de estándares prohíbe. |
| Lo que SHACL Core no expresa: restricciones entre campos/nodos, unicidad, agregaciones | SHACL-SPARQL y SHACL-AF, ya encendidos con `pyshacl.validate(..., advanced=True)` en el adaptador (`17-estandares.md` §2); en sldb, `RuleDoc` (`docs/architecture/rules.md` §1: `subject`/`where`/`condition`/`severity`/`moment`) | El mapeo explícito `RuleDoc` → forma SHACL-AF/SPARQL o a vista con condición, caso por caso | `RuleDoc` ya tiene hallazgos, severidad y momento de evaluación: el estándar cubre el predicado, no hay que tirar esa maquinaria (§9 lo detalla). |
| Comprobar devuelve hallazgos; bloquear la escritura lo decide la operación | sldb: `rules check`/`rules explain` con `Finding` (`rules.md` §4–5); kimun: hooks `def-hook` para rechazar en caliente (`17-estandares.md` §2) | Unificar el punto único: ¿el hallazgo SHACL nace como `Finding` de sldb o como resultado de validación del adaptador? | El kernel comprueba; qué se hace con el hallazgo es de la operación, no del modelo. |

**Decidido por JP (2026-12-14), se adopta la recomendación — dónde vive la comprobación.**
Opciones: (a) namespace propio del kernel de grafo (diseño de spec §5);
(b) evaluar la forma es una consulta, y rechazar es un hook de Acción (diseño
de kimun); (c) en sldb: familia de reglas builtin como las de
`tag_namespaces` (ver §9).
Recomendación: (c) en sldb — ya es el patrón probado para comprobaciones que no
son `RuleDoc` de usuario; (b) es el equivalente en kimun y se adopta al
implementar sobre kimun, no antes.

## 5. El plugin: ontología primero, documento como proyección

| Decisión | Pieza existente | Qué falta | Por qué |
|---|---|---|---|
| Un plugin declara primero su ontología (clases y relaciones como casos de la base) y después sus modelos | `def-projection` en kimun compila la entrada contra su `sh:NodeShape` y verifica paridad bidireccional de campos (`projection.cljc:157` `validate-projection!`, `:218` `projection-descriptor`, `:400` `coerce-and-validate-fields`, `:583` `read-document`, `:800` `project-document`) | Que la carga de un plugin sldb exija la ontología antes que los tipos de documento, y rechace tipos/comandos que nombren una clase no declarada | La clase dice qué es una cosa; el documento es una forma de escribirla, no el lugar donde se define. |
| Modelo de documento = proyección de una clase: separar anclaje (lectura) de generación (escritura) | kimun `kimun/docs/v2/16-modelos-como-subgrafos.md` §2 (anclaje vs generación, autoridad `source` vs `generado`), §3.4 (descriptor con `:anchoring`/`:generation`), §4 (herencia `:base` DAG con `isa?`); M1a implementada (`kimun.surface.models.subgraph`), resto Etapa A | El puente clase→campos de documento en sldb: cada propiedad `sh/property` de la forma ya sale como campo (`fields-from-shape`), pero falta la regla de qué propiedad es sección, campo o relación | Una misma clase admite varias generaciones sin tocar el anclaje: ese es el desacople que el `:template` único v1 no tenía. |
| Dos jerarquías que no se mezclan: tipo por la forma del texto vs clase por lo que algo es | sldb: `def-type` análogo actual es el modelo de documento (plantilla y campos); kimun spec 16 §4: herencia de clase por `:base` | Decidir si se unen con una relación (`projects-as` del diseño de spec) o si la forma SHACL es una sola con dos clases de forma | Un patrón sobre un texto y una cardinalidad sobre una relación son restricciones de cosas distintas, aunque compartan lenguaje. |

**Decidido por JP (2026-12-14), se adopta la recomendación — una forma o dos.**
Opciones: (a) una sola forma SHACL: `def-type` se reescribe como forma (diseño
de kimun); (b) dos jerarquías unidas por `projects-as` (diseño de spec §4);
(c) un solo lenguaje de formas, dos clases de forma con nombre distinto: una
sobre lo anclado, otra sobre el grafo.
Recomendación: (c) — conserva el desacople semántico de (b) con el lenguaje
único de (a) que `projection.cljc` ya implementa. Es la diferencia real nº 2 de
la comparación de spec.

**Decidido por JP (2026-12-14), se adopta la recomendación — relaciones de más de dos extremos.**
kimun tiene exactamente dos argumentos; RDF lo resuelve con nodo intermedio y
una proposición puede ser nodo (`prop:<id>`). Recomendación: nodo intermedio
con clase propia, y no abrir el tema hasta que un caso real lo exija (ya era la
posición sin decidir del diseño de spec; sigue sin caso que lo pida).

## 6. Consultar: SPARQL portable, Datalog interno

| Decisión | Pieza existente | Qué falta | Por qué |
|---|---|---|---|
| SPARQL 1.1 como consulta portable entre motores (property paths `rdfs:subClassOf+`, `skos:broader*`) | kimun `lib/rdf/sparql.cljc` con pyoxigraph, «acordado» para el Anillo 2 (`17-estandares.md` §2) | Nada para leer; falta decidir si se traduce SPARQL→Datalog para el Anillo 0 o si SPARQL corre solo sobre la proyección TriG | Adentro un solo lenguaje de consulta; afuera, el estándar que cualquier motor entiende. |
| Datalog queda como consulta interna del Anillo 0 | `kernel/query/datalog.cljc` en kimun; en sldb, el camino de consultas del grafo ya existente | Declarar qué reglas de derivación (§3) viven en Datalog y no se reescriben en SPARQL | Datalog no es estándar W3C: es legítimo adentro, pero no es la superficie portable. |

## 7. Procedencia y anclas: PROV-O y Web Annotation

| Decisión | Pieza existente | Qué falta | Por qué |
|---|---|---|---|
| Quién lo dijo: `:by`/`:how`/`:at` salen como PROV-O (`wasAttributedTo`, `wasGeneratedBy`, `wasRevisionOf`); la escritura como `prov:Activity` | `vocab/prov.clj` compilado; `lib/rdf/turtle.cljc` ya emite atribución («en uso»); actividades «acordado» en `17-estandares.md` §1 | Emitir la actividad de escritura completa, no solo la atribución | PROV-O es el estándar de «quién lo dijo y de dónde salió»: el bloque de procedencia de sldb mapea sin inventar términos. |
| El ancla `(at archivo trozo)` es Web Annotation: `oa:SpecificResource` + `oa:hasSource`/`oa:hasSelector` | `vocab/oa.clj` compilado; `turtle.cljc` regla `:anchor` ya proyecta anclas con `TextQuoteSelector` y `FragmentSelector` RFC 5147 («en uso en la proyección», `17-estandares.md` §3) | Cerrar la salida OA en los lectores de código de sldb (hoy el manual lo marca «falta la salida en Web Annotation») | Es la forma estándar de «esto está en este trozo de este archivo»: `AnchorDoc`/`CodeAnchorDoc` no necesitan gramática propia. |
| Literales con tipo (valor + tipo XSD, textos con idioma) | kimun lo implementa en el kernel (decisión de JP recogida en la comparación de spec); `projection.cljc:67` `normalize-xsd` | Nada de diseño; medir el costo al importar vocabularios grandes antes de exigirlo en todo literal | Sin tipo, `1` y `"1"` son el mismo texto y la comprobación de forma no puede distinguirlos. |

## 8. Sugerir términos (el paso del explorador)

El diseño de spec §9 propone emparejar texto→término con Jev/TypeSafe por
niveles y registrar el resultado como `:proposed`. Verificación actual:
`:proposed` sigue reservado en kimun y ningún productor lo emite todavía; el
manual de estándares no lo registra como estándar (correctamente: es un juicio
de lenguaje, no un formato).

| Decisión | Pieza existente | Qué falta | Por qué |
|---|---|---|---|
| Sugerir entra como propuesta `:proposed` con autor, probabilidad y tramo anclado (OA); nunca como hecho declarado | Mecanismo `:proposed` reservado en kimun; anclas OA de §7 | El productor (niveles Choice/Noul del diseño de spec §9) y los umbrales, a fijar con datos | Una sugerencia es un juicio sobre lenguaje: tiene que poder descartarla una persona sin sostén que se caiga. |

**Decidido por JP (2026-12-14), se adopta la recomendación — alcance de la sugerencia en el primer corte.**
Opciones: (a) solo término→tramo; (b) término→tramo y «dos tramos dicen lo
mismo» (etapa de juntar); (c) ninguno hasta que el kernel compruebe.
Recomendación: (a) — el explorador de referencia demuestra ese paso andando; el
de juntar se suma cuando haya dos fuentes reales que juntar.

## 9. Qué pasa con lo que sldb ya registra

Tabla de migración de diseño (sin implementar). Cada fila nombra el archivo
real de sldb en `origin/main` que hoy lo sostiene.

| Hoy en sldb | Pieza estándar/kimun que lo cubre | Qué falta | Por qué |
|---|---|---|---|
| `tag_namespaces` (`docs/architecture/tags.md` §1: `name`, `hierarchical`, `anchored_by`, `tag_models`; `definition`/`scope_note`/`examples` ya son SKOS) | SKOS: el namespace es un `skos:ConceptScheme`, cada tag un `skos:Concept`, `hierarchical` es `skos:broader` | Declarar el mapping nombre→IRI del esquema; `anchored_by` no tiene término SKOS (es una comprobación, ver abajo) | La mitad documental ya habla SKOS sin decirlo; falta que la jerarquía también. |
| Familia builtin `builtin:tag_namespace:<name>` (`tags.md` «What the family checks»: prefijos anclados por `Anchor.field`) | SHACL: cada prefijo requerido es un `sh:minCount`/forma sobre el documento; el ancla es un nodo OA | Decidir si la familia se reescribe como formas o se conserva como reglas builtin que *leen* la ontología | Ya es una comprobación por familia con hallazgos `error`: el patrón encaja en §4 sin cambiar su contrato. |
| DAG semántico: `sldb semantic parent add` / `equivalent add` / `show` (`sldb semantic --help`: `parent`, `equivalent`, `show`; API en `components/sldb/stores/tags/semantic/dag_writes.py`) | `skos:broader` (o `rdfs:subClassOf` si el tag es clase) y `skos:exactMatch`/`owl:sameAs` para equivalencias entre stores | Decidir `broader` vs `subClassOf` según si el nodo es concepto o clase (depende de §5) | El CLI ya separa padre de equivalente: ese es exactamente el par SKOS/RDFS. |
| `RelationTypeDoc` (`components/sldb/models/relation_type_doc.py`: `source_types`, `target_types`, `cardinality`, `direction`, `axis`, `condition`) | Una propiedad con forma: `rdfs:domain`/`rdfs:range` (o `sh:class` en la propiedad shape), `sh:minCount`/`sh:maxCount` por cardinalidad; las builtin ya están tabuladas en `components/sldb/models/builtin_relation_types.py` (`semantic_parent`, `semantic_equivalent`, `extends`…) | Traducir `direction: undirected` (materializar al revés) y `condition` (hoy un predicado `sldb --where`) a forma SHACL-AF o conservarlos como extensión declarada | Es la misma información con otros nombres: el estándar ya dice «de dónde sale, adónde llega, cuántas veces». |
| Los tres vocabularios del tipo de enlace (predicados, tipos de relación, predicados de enlace) y el eje de predicado 5W1H (`axis`: WHAT/WHY/HOW/WHERE/WHEN/PROVENANCE, en `relation_type_doc.py:axis`) | Una sola cosa: propiedades. El eje no existe en RDF: queda como propiedad propia del nodo-relación (extensión declarada, no estándar) | Decidir el término propio del eje y en qué contexto vive | Tres listas para «qué verbos hay» se unifican al ser propiedades del mismo grafo; el eje es conocimiento de sldb, no del estándar, y debe decirse como extensión. |
| `RuleDoc` y el lenguaje de predicados (`docs/architecture/rules.md`, `rules-language.md`; evaluación por `GraphBackend.eval`) | SHACL Core para cardinalidad/tipo/patrón/valores; SHACL-SPARQL/AF para el resto (`17-estandares.md` §2 lo declara «acordado como el lugar de lo que SHACL Core no expresa, sin dialecto propio») | Contar cuánto de `RuleDoc` real cabe en SHACL y cuánto queda como regla propia (el diseño de spec ya dejó este conteo abierto) | El lugar acordado para lo que SHACL Core no expresa es SHACL-AF, no un dialecto nuevo. |
| `sldb stores semantic-export` (contrato congelado `sldb_kgdb_semantic_export` v1, `docs/architecture/semantic-export-boundary.md`) | La exportación Turtle/TriG es la proyección de §2; PROV-O sale aparte | Versión nueva del contrato si cambia el payload; nunca renombrar (el contrato está congelado por test) | El borde ya es un contrato versionado: la ontología se suma como payload, no como ruptura. |
| Modelos federados: dueño del modelo, herencia sin copia (`docs/architecture/model-federation-on-the-graph.md` §1–3: `links_to`, `has_model` con origen) | La federación ya es grafo: `links_to` entre stores y clase dueña identificada por IRI | Que «pisar un modelo» sea una subclase declarada (`rdfs:subClassOf`) y no un choque de nombres (ya es la propuesta §4 de ese documento) | El dueño se nombra por IRI y el que usa hereda: la ontología lo dice en el grafo, no en una copia del registro. |
| Lo que deja de ser documento: ficha de símbolo de código, revisión, corrida | Nodo tipado con clase (spec 16 §2.3: autoridad en los datos de instancia si es `generado`) | La clase de cada uno y sus formas | Un símbolo no tiene plantilla de prosa: tiene clase, ancla OA y relaciones. |

**Discrepancia con el diseño de spec, declarada:** el diseño de 2026-11-30
proponía once nombres propios en un contexto `onto` y leer Turtle con
`reading` en cada carga. La comparación con kimun ya lo corrigió (JP pidió
nombres del estándar y vocabularios compilados), y hoy kimun lo implementa así
(§1–§3). Este documento toma la versión corregida; el de spec queda como
registro histórico de la primera pasada.

## 10. Qué no se hace

- No se implementa nada en esta corrida: ni modelos, ni código, ni el lector
  de Turtle en sldb. El adaptador Python con rdflib de kimun (solo al compilar)
  es la pieza que gana frente a escribir un lector propio: queda fuera del
  kernel de Clojure.
- No se exige vocabulario para que un nodo entre (mundo abierto al entrar,
  cerrado al comprobar una clase que se declara cerrada).
- No se pone un razonador OWL completo en el Anillo 0: se conserva todo el
  vocabulario importado y se entiende un subconjunto (pendiente en §3).
- No se toca el contrato congelado de `semantic-export` (§9).

## 11. Lo que este diseño destraba

1. **El rediseño de comandos de sldb** (tarea siguiente, posterior al refactor
   a módulos): con la ontología declarada primero, la entrada de cada comando
   se deriva de la forma de la clase (`sh/property` → campo/argumento) y las
   operaciones de crear/leer/cambiar se derivan por clase. Sin este diseño, el
   rediseño tendría que inventar otra vez qué es una clase.
2. **E2 de deskops** (del consumidor): un plugin que declara primero su
   ontología puede validar y consultar sus documentos contra formas estándar en
   vez de contra el modelo copiado en el registro; es el paso que la federación
   de modelos lleva esperando (§9, fila de modelos federados).
3. La retirada de mecanismos duplicados en sldb (tres vocabularios de enlace
   → propiedades; `RuleDoc` parcial → SHACL-AF), cada uno solo cuando su
   consumidor lo pida y con el conteo de §9 hecho.

## Fuentes verificadas

sldb (este repo, `origin/main`): `docs/architecture/tags.md`,
`docs/architecture/rules.md`, `docs/architecture/model-federation-on-the-graph.md`,
`docs/architecture/semantic-export-boundary.md`,
`docs/spec/mecanismos/modelo-semantico.md`,
`docs/spec/mecanismos/modelo-semantico-comparacion.md`,
`docs/spec/principios/fundamentos.md`, `docs/spec/estructuras.md`,
`components/sldb/models/relation_type_doc.py`, `components/sldb/models/builtin_relation_types.py`,
`components/sldb/stores/tags/semantic/dag_writes.py`, salida de `sldb semantic --help`
(subcomandos `parent`, `equivalent`, `show`).

kimun (solo lectura, `~/proyectos/kimun @ e77f39a1`): `kimun/resources/kimun/vocab/`
(`sources.edn`, `skos.clj`, `sh.clj`, `prov.clj`, `owl.clj`, `rdfs.clj`),
`kimun/src/kimun/lib/models/projection.cljc`, `kimun/docs/v2/16-modelos-como-subgrafos.md`,
`kimun/docs/v2/17-estandares.md`, `kimun/docs/v2/drafts/diseno-modelo-semantico-del-grafo.md`
(el diseño independiente de kimun, ya comparado en spec).
