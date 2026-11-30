# El modelo semántico del grafo, y cómo se implementaría en kimun

Clase de página: diseño propuesto, sin aprobar. Fecha: 2026-11-30. Autor: el agente de sldb.
Se escribió sin leer el diseño que el agente de kimun hizo por su lado
(`kimun/docs/v2/drafts/diseno-modelo-semantico-del-grafo.md`, en el repo de kimun). La comparación de
los dos está en [`modelo-semantico-comparacion.md`](modelo-semantico-comparacion.md).

Lo que dice sobre kimun se leyó en su código el 2026-11-30 (commit `a9761a68`).

## El punto de partida

sldb y kimun son documentos y grafos (JP, 2026-11-30). Los documentos tienen modelo: una
plantilla y sus campos, contra los que se validan y por los que van y vuelven. El grafo no
tiene modelo. Sus nodos y relaciones llevan nombres que cada proyecto inventó, sin nada que
diga qué clases hay, qué relaciones se permiten entre ellas ni cómo se comprueba.

El modelo de un grafo es una ontología, y ya tiene un lenguaje estándar:

| Qué | Estándar |
|---|---|
| Hechos | triples (RDF) |
| Clases, propiedades, jerarquía, "es la misma que" | RDFS, OWL, SKOS |
| Lo que tiene que cumplirse | SHACL |
| Preguntar | SPARQL |
| Quién lo dijo y de dónde salió | PROV-O |

El ejemplo que lo muestra andando es <https://onto-explorer.codesupreme.ai/>: un texto que
describe un dominio, doce vocabularios estándar, un término sugerido con su razón para cada
cosa que el texto pide, la persona elige, y sale un archivo Turtle.

Va en el kernel, y es parte de los plugins y previo a ellos (JP, 2026-11-30).

## Lo que kimun ya tiene

| Pieza | Dónde | Qué hace |
|---|---|---|
| Proposición `(R A B)` en un contexto | `kimun.kernel.graph.db` | es un triple, con `:how`, `:by` y `:at` |
| `(relation nombre "doc")` | `kimun.lib.declare.declare` | define una relación. Solo lleva un texto |
| Contexto (`ns`) y `:require` entre contextos | ídem | el nombre completo de una relación es `contexto/nombre` |
| Nodos: término, ancla, archivos, generado, proposición, literal | `kimun.kernel.graph.types` | una proposición puede ser nodo de otra |
| Jerarquía por puntos (`UI.view` sobre `UI.view.dashboard`) | ídem | calculada, sin autoridad |
| `def-type` y `type-of` | `db`, `kimun.lib.typing.typing` | un tipo por la forma: clase de parte, patrón, largo, secciones. `type-of` deja una proposición `isa` |
| `def-view` | `db`, `kimun.kernel.query.views` | una consulta declarada: un eje |
| `reading` | `kimun.lib.declare.reading` | una función que lee archivos y deja proposiciones observadas |
| Datalog con reglas | `kimun.kernel.query.datalog` | la consulta |
| `:proposed` | `db` | reservado; nada lo produce todavía |
| Sostén: `supports`, certeza, consecuencias | `kimun.kernel.support.support` | lo sabido se sostiene o no |

Lo que falta se ve en la segunda fila. Una relación no dice entre qué clases va, ni cuántas
veces, ni qué otra relación es su inversa o su caso general. Y `def-type` es el tipo por la
forma. El tipo por lo que algo es no tiene dónde declararse.

## Decisiones del diseño

### 1. No se mete un motor RDF. La proposición ya es el triple

kimun guarda `(R A B)` con autor y forma de saberse. Eso es un triple con más información de la
que RDF trae. Meter un almacén RDF al lado serían dos grafos y dos lenguajes de consulta.

RDF, Turtle y SPARQL quedan como idiomas del borde: se lee y se escribe en ellos, por
proyección.

### 2. La ontología se declara con proposiciones, no con una estructura nueva

El modelo del grafo se dice en el mismo grafo. Hace falta un vocabulario mínimo de relaciones
con significado fijo, que vive en un contexto del kernel (propongo `onto`):

| Relación | Dice | Su par estándar |
|---|---|---|
| `(sub A B)` | la clase A es un caso de B | `rdfs:subClassOf`, `skos:broader` |
| `(sub-rel r s)` | la relación r es un caso de s | `rdfs:subPropertyOf` |
| `(from r C)` | r sale de cosas de clase C | `rdfs:domain`, `sh:targetClass` |
| `(to r C)` | r llega a cosas de clase C, o a un tipo de dato | `rdfs:range`, `sh:class`, `sh:datatype` |
| `(at-least r n)`, `(at-most r n)` | cuántas veces por nodo | `sh:minCount`, `sh:maxCount` |
| `(inverse r s)` | s es r al revés | `owl:inverseOf` |
| `(chains r)` | r se encadena: de A a B y de B a C da de A a C | `owl:TransitiveProperty` |
| `(same a b)` | a y b son la misma cosa | `owl:sameAs`, `skos:exactMatch` |
| `(closed C)` | un nodo de clase C no admite relaciones que C no nombre | `sh:closed` |
| `(iri x "…")` | el nombre global de x | el IRI |

`isa` ya existe y es `rdf:type`.

Por qué así:

- Cada afirmación del modelo trae autor y forma de saberse, como cualquier hecho.
- Sostén vale también para el modelo. Una clase leída de un vocabulario estándar es un hecho
  observado y anclado a ese archivo: si el estándar cambia, se nota y la consecuencia baja.
- Una relación ya es un nodo consultable (`rel:`), así que se puede hablar de ella.
- No se agrega ninguna forma nueva al lenguaje de declaraciones.

Son once relaciones. Es el núcleo de SHACL y el perfil de OWL pensado para reglas. Lo demás
(restricciones escritas como consulta, disyunción de clases, negación) queda fuera, y se
agrega solo cuando un caso real lo pida.

### 3. Contexto = prefijo = espacio de nombres

`prov/wasAttributedTo` en kimun y `prov:wasAttributedTo` en Turtle son el mismo nombre. Un
contexto declara su IRI base una vez:

```clojure
(ns prov)
(iri prov "http://www.w3.org/ns/prov#")
```

Con eso cada término y cada relación del contexto tiene nombre global sin escribirlo. Calza con
lo que JP decidió el 2026-11-28: un store es un espacio de nombres, no un esquema de base de
datos. Dos stores que requieren el mismo contexto ya hablan de lo mismo, y `same` cubre el
resto.

### 4. Dos jerarquías que no se mezclan

- `def-type` sigue siendo el tipo por la forma: cómo es un texto.
- La clase es un término, con `sub`, `from`, `to` y lo demás: qué es una cosa.

Un nodo puede tener las dos. Se unen con una relación más, fuera del kernel, en la librería de
modelos:

```clojure
(projects-as org/OrganizationalUnit DepartmentDoc)
```

que dice: la clase tal se proyecta a texto con el tipo de documento tal. Cada propiedad de la
clase se corresponde con un campo o una sección del tipo. El modelo de documento deja de ser el
lugar donde se define la clase y pasa a ser una forma de escribirla.

La jerarquía por puntos sigue como está: calculada. Un `sub` declarado la reemplaza.

### 5. Comprobar es del kernel; decidir qué se hace con el hallazgo, no

Una función pura sobre el grafo devuelve los incumplimientos del modelo:

- una proposición `(r a b)` donde a no es de la clase que `from` pide, o b de la que `to` pide;
- un nodo con menos o más relaciones r que las permitidas;
- un nodo de clase cerrada con una relación que la clase no nombra;
- una relación usada sin estar definida.

Cada hallazgo nombra la proposición, su lugar y quién la dijo, y dice hasta dónde miró.

Es la comprobación del modelo del grafo, igual que `valid-type-def?` es la de un tipo. Propongo
`kimun.kernel.graph.schema`. Si un hallazgo bloquea una escritura o solo se informa lo decide
la operación (`kimun.ops`), no el kernel.

La comprobación es de mundo cerrado, como SHACL: lo que no está dicho, falta.

### 6. Derivar es consulta, y lo derivado es calculado

Lo que se sigue del modelo se escribe como reglas de Datalog en `kimun.kernel.query`:

- `sub` y `sub-rel` se encadenan;
- si `(isa x A)` y `(sub A B)`, entonces `(isa x B)`;
- `inverse`, `chains`, y `same` como relación de equivalencia.

Todo lo derivado queda con `:how :calculated`: se puede rehacer y no tiene autoridad.

Una regla que **no** se pone: deducir la clase de un nodo por la relación que usa. En OWL,
`(from r C)` permite concluir que quien usa r es un C. Aquí `from` solo comprueba. Si se
dedujera, un error de tipeo crearía clases en vez de dar un hallazgo.

### 7. Los vocabularios estándar son contenido, y entran por `reading`

Un vocabulario es un archivo Turtle que se lee como cualquier fuente:

```clojure
(ns vocab.prov)
(iri vocab.prov "http://www.w3.org/ns/prov#")
(reading (files "vocab/prov.ttl") rdf/terms)
```

El lector deja proposiciones observadas (`sub`, `from`, `to`, `iri`), ancladas al archivo. No
es código del kernel: es una librería, `kimun.lib.rdf`, que también escribe Turtle.

Lo que acompaña al kernel como base es una selección corta: procedencia (PROV-O), categorías
(SKOS), descripción de un recurso (Dublin Core) y tiempo (OWL-Time). Los otros ocho del
explorador los enlaza quien los necesite.

Hay que escribir el lector de Turtle o conseguirlo: kimun corre sobre Clojure sin dependencias
y sus pods son propios (hoy solo tree-sitter). Un subconjunto de Turtle alcanza para leer
vocabularios, pero no lo medí.

### 8. Un plugin declara primero su ontología

Hoy `def-plugin` lleva documentación, versión, comandos y opciones. Le falta lo primero:

1. su contexto, con sus clases y relaciones, como casos de las de base (`sub`, `sub-rel`);
2. sus tipos de documento, cada uno atado a una clase con `projects-as`;
3. sus vistas, que son consultas sobre esas clases;
4. sus comandos, cuya entrada se describe con la forma de la clase.

La carga sigue ese orden, y la comprobación del punto 5 rechaza un plugin cuyos tipos o
comandos nombran una clase que nadie declaró.

Con esto una operación de crear, leer o cambiar se puede derivar por clase, y su entrada en
JSON sale de las propiedades de la clase. Es lo que necesita el rediseño de comandos.

### 9. Sugerir un término: Jev, y el resultado es una propuesta

El explorador empareja por palabras clave, y lo dice: "encuentra palabras, no significado". Ese
paso es un juicio sobre lenguaje, y para eso está Jev (TypeSafe).

Dos juicios:

**Qué término corresponde a un tramo de texto.** Con varios cientos de candidatos no se
pregunta todo de una vez. Se baja por niveles, como en la clasificación jerárquica de TypeSafe:

1. una `Choice` sobre las ideas (quién, organización, cuándo, dónde, categoría, medida,
   derechos, y "ninguna");
2. una `Choice` sobre los términos de esa idea en los vocabularios enlazados, con "ninguno";
3. donde haga falta distinguir clase de relación, un `Noul` por candidato.

**Si dos tramos de fuentes distintas dicen lo mismo.** Es la etapa de juntar. Una `Choice` con
tres salidas (dice lo mismo, lo contradice, no habla de eso), sobre los dos tramos.

En los dos casos el resultado entra como proposición `:proposed`, con `:by "jev"`, la
probabilidad y el tramo anclado. Es el primer productor de `:proposed`, que hoy está reservado.
Una persona la declara o la descarta. Nunca entra como declarada.

La probabilidad de Jev alimenta la medida de certeza que quedó abierta en el nivel 2. Los
umbrales (TypeSafe sugiere partir en 0,7 y 0,3 para un `Noul`) se fijan con datos del proyecto,
no se copian.

Va en una librería, `kimun.lib.suggest`. El kernel solo necesita aceptar `:proposed`, que ya lo
hace.

### 10. Salir a Turtle y entrar desde SHACL

- Escribir Turtle es una proyección, y declara lo que toda proyección: sus reglas, qué
  conserva y cómo se comprueba, que es volviendo a leer y comparando.
- Lo que RDF no trae (autor, forma de saberse, lugar) sale aparte, con PROV-O.
- SPARQL y un validador SHACL corren sobre esa salida con herramientas que ya existen. Un
  traductor de SPARQL a Datalog es posible para los patrones simples y no es urgente.
- Leer un archivo SHACL y dejarlo como proposiciones (`from`, `to`, `at-least`, `closed`) es
  otro lector de `kimun.lib.rdf`.

## Dónde va cada cosa

| Pieza | Módulo |
|---|---|
| Las once relaciones del modelo y la comprobación | kernel, Grafo |
| Las reglas que derivan | kernel, Consulta |
| Que un hecho del modelo se sostenga o caiga | kernel, Sostén. Ya funciona, no se toca |
| Leer y escribir Turtle y SHACL | librería |
| `projects-as` y la correspondencia entre propiedad y campo | librería de modelos |
| Sugerir con Jev | librería |
| Los vocabularios | contenido, en ningún módulo |
| Que un hallazgo bloquee o no | operaciones |

## Lo que sldb ya registra, y a qué pasa

| Hoy en sldb | Pasa a |
|---|---|
| Espacio de etiquetas (`tag_namespaces`) | un contexto, con su IRI |
| `sldb semantic parent add` | `sub` |
| `sldb semantic equivalent add` | `same` |
| `RelationTypeDoc`: origen, destino, cardinalidad | una relación con `from`, `to`, `at-least`, `at-most` |
| El eje 5W1H de un predicado | una propiedad propia de la relación; RDF no la tiene |
| Predicados, tipos de relación y predicados de enlace | una sola cosa: relaciones |
| Modelo de documento | `def-type` más `projects-as` hacia su clase |
| `RuleDoc` | lo que cabe en las once relaciones pasa a ellas; el resto queda como vista con condición |
| Ficha de un símbolo de Python, revisión, corrida | un nodo con su clase, sin documento |

## Orden mínimo

1. Las relaciones del modelo en el contexto `onto` y la comprobación de `from`, `to` y
   cardinalidad.
2. `iri` por contexto y `same`.
3. Las reglas que derivan.
4. Un vocabulario de base leído desde Turtle. Parto por PROV-O: es el que kimun ya vive, con
   `:how` y `:by`.
5. `projects-as` con un tipo de documento real de deskops.
6. Sugerir con Jev, sobre un texto real.
7. Escribir Turtle.

Los pasos 1 a 3 no dependen de nada de afuera.

## Sin decidir

- Los nombres de las once relaciones. Elegí palabras cortas; pueden ser las del estándar.
- Si la comprobación es de Grafo o es un módulo aparte. La puse en Grafo porque es el modelo
  del grafo, pero "comprobar" hoy no tiene módulo en `modulos.md`.
- Relaciones de más de dos lados. kimun tiene exactamente dos argumentos. RDF lo resuelve con
  un nodo intermedio, y aquí una proposición puede ser nodo. No vi un caso que lo exija.
- Valores con unidad (QUDT). Hoy un literal es texto, número, palabra clave o booleano.
- Si el IRI es obligatorio o un contexto puede no tenerlo.
- Cuánto de `RuleDoc` cabe en las once relaciones. No lo conté.
- Cómo se resuelve que dos vocabularios enlazados definan el mismo término con distinto
  alcance.
