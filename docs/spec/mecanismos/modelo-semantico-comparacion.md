# Modelo semántico del grafo: comparación de los dos diseños

Clase de página: comparación, para que JP decida. Fecha: 2026-11-30.

Se comparan dos diseños escritos por separado:

- **sldb**: [`modelo-semantico.md`](modelo-semantico.md), del agente de sldb.
- **kimun**: `kimun/docs/v2/drafts/diseno-modelo-semantico-del-grafo.md`, en el repo de kimun (commit
  `a9761a68`), de su coordinador.

El de kimun partió con ventaja en dos cosas: midió los quince vocabularios (tripletas, clases,
propiedades y qué pide cada uno) y tenía respuestas de JP que el de sldb no conocía. Esas
respuestas están citadas en su sección 1.

## En qué coinciden

| Punto | Los dos dicen |
|---|---|
| El triple | La proposición `(R A B)` ya es el triple. No se mete un motor RDF |
| La ontología | Se declara con proposiciones, en el mismo grafo |
| El nombre global | Un IRI por contexto; contexto = prefijo |
| Derivar | Reglas de Datalog del perfil OWL RL, en Consulta; lo derivado es calculado |
| La jerarquía por puntos | Es subclase, calculada |
| Comprobar | Estilo SHACL, da hallazgos; que un hallazgo rechace una escritura se decide aparte |
| SPARQL | Entra traducido a Datalog. Adentro hay un solo lenguaje |
| Procedencia | `:how` y `:by` salen como PROV-O |
| Vocabularios | Son contenido; quedan anclados a su fuente por huella, y Sostén avisa si cambia |
| Plugins | Declaran primero su ontología; el modelo de documento es proyección de una clase |
| Qué no se hace | Exigir un vocabulario para entrar; un razonador OWL completo |

## Donde JP ya decidió, y el diseño de sldb queda corregido

Según las palabras de JP citadas en el documento de kimun:

| Punto | sldb proponía | JP dijo | Queda |
|---|---|---|---|
| Nombres de las relaciones del modelo | once nombres propios y cortos (`sub`, `from`, `to`…) en un contexto `onto` | "aprovechar el vocabulario estándar que ya existe"; "los nombres van a ser compatibles pero la gramática va a ser clojure" | los de kimun: `rdfs/subClassOf`, `rdfs/domain`, `owl/inverseOf` |
| Cómo entra un vocabulario | leído desde Turtle con `reading` en cada carga | "me hace mucho más sentido dejarlo compilado desde antes" | el de kimun: `kimun vocab compile`, una vez, versionado |
| Literales con tipo | sin decidir | sí, en el kernel | el de kimun: valor más tipo XSD, y textos con idioma |

En los tres el diseño de sldb estaba equivocado o incompleto. El de sldb los tenía anotados como
puntos sin decidir, salvo el segundo.

## Donde kimun ve más

- **Los vocabularios reales no caben en once relaciones.** kimun contó 717 nodos anónimos en
  QUDT, 193 en OWL-Time y 165 en PROV, más listas y restricciones. Con el subconjunto de sldb
  esos vocabularios no vuelven enteros al exportar. kimun agrega al kernel términos anónimos con
  identidad por contenido y colecciones como valor.
- **Dependencias que no estaban en la lista**: Dublin Core Elements, vCard y VANN.
- **La comprobación de ida y vuelta al compilar**: compilar, cargar, exportar y comparar por
  isomorfismo. sldb solo decía "volver a leer y comparar".
- **Desbloquea algo concreto**: retirar el store viejo de kimun, porque el registro de archivo a
  modelo pasa a ser una proposición de tipo.
- **`schema.org` dice "puede", no "es"** (`domainIncludes`). kimun lo trata como propuesta y no
  como consecuencia.

## Donde sldb ve más

- **Sugerir un término con Jev.** kimun no tiene el paso que hace el explorador: de un tramo de
  texto a un término. sldb lo diseña con TypeSafe, por niveles, y el resultado entra como
  `:proposed`. También el juicio de si dos tramos dicen lo mismo, que es la etapa de juntar.
- **Qué pasa con lo que sldb ya registra**: espacios de etiquetas, DAG semántico, equivalencias,
  tipos de relación, predicados y reglas, cada uno con su destino. Y el eje 5W1H, que RDF no
  tiene.
- **La entrada de los comandos sale de la forma de la clase**, que es lo que necesita el
  rediseño de comandos.
- **Qué deja de ser documento**: símbolos de código, revisiones y corridas pasan a nodos con
  clase.

## Diferencias reales, para que JP decida

### 1. Dominio y rango: ¿comprueban o deducen?

- **kimun**: `rdfs:domain` y `rdfs:range` son consecuencias calculadas. Si alguien usa la
  relación, se deduce la clase del nodo.
- **sldb**: solo comprueban. Si alguien usa la relación con un nodo de otra clase, es un
  hallazgo.

El argumento de sldb: si se deduce, un error de tipeo crea una clase en vez de dar un aviso. El
de kimun: es lo que el estándar dice, y lo deducido no tiene autoridad.

Recomendación del agente de sldb: que comprueben. Para deducir ya existe `sh:targetClass` del
lado de las formas, y la versión "puede" de schema.org que kimun ya trata como propuesta.

### 2. `def-type`: ¿se funde con la forma SHACL o queda aparte?

- **kimun**: `def-type` pasa a escribirse como forma SHACL. Sus restricciones de texto
  (`:pattern`, `:min-length`) se mapean a `sh:pattern` y `sh:minLength`. Una sola cosa.
- **sldb**: dos jerarquías separadas. `def-type` es el tipo por la forma del texto; la clase es
  el tipo por lo que algo es. Se unen con una relación, `projects-as`.

El principio 5 pregunta si algo "mezcla el tipo por la forma con el tipo por lo que algo es".
La propuesta de kimun usa un solo lenguaje para los dos, que no es lo mismo que mezclarlos,
pero hay que mirarlo: un patrón sobre un texto anclado y una cardinalidad sobre una relación
son restricciones de cosas distintas.

Recomendación: un solo lenguaje de formas, como kimun, pero dos clases de forma con nombre
distinto, una sobre lo anclado y otra sobre el grafo.

### 3. Dónde vive la comprobación

- **kimun**: evaluar una forma es una consulta, en Consulta. Rechazar una escritura es un hook
  de Acción.
- **sldb**: un namespace propio en Grafo; bloquear o no lo decide la operación.

Es casi lo mismo. La de kimun es mejor en lo segundo: usa Acción, que es donde el spec pone lo
que el sistema hace. Depende de que Acción exista.

### 4. Cuánto de OWL y SHACL entra

- **kimun**: todo lo que los vocabularios traen, con nodos anónimos y colecciones.
- **sldb**: un subconjunto de once relaciones, y se amplía cuando un caso lo pida.

Depende de si importar un vocabulario tiene que conservarlo entero. Si la ida y vuelta es
requisito, gana kimun. Recomendación: la de kimun para guardar, y el subconjunto de sldb como
lo que el kernel **entiende** (deriva y comprueba). Lo demás se guarda y se exporta sin
interpretarlo.

### 5. Quién lee RDF

- **kimun**: un adaptador en Python con rdflib, solo al compilar.
- **sldb**: no lo resolvió.

Gana kimun. Queda una dependencia de Python en una herramienta de compilación, no en el motor.

## Lo que falta en los dos

- El eje 5W1H de una relación: sldb lo nombra, ninguno dice cómo se declara.
- Qué hacer cuando dos vocabularios definen el mismo término con distinto alcance. El
  explorador lo muestra como "se solapan"; ninguno de los dos diseños lo convierte en regla.
- Cuánto cuesta cargar `schema.org` (17.515 tripletas) con las reglas de derivación andando.
  kimun propone una caché; nadie lo midió.
- La pantalla: comparar por idea y elegir. Es una vista de graph_ui y no está en ninguno.

## Propuesta de síntesis

Tomar el diseño de kimun como base, porque midió y recoge lo que JP ya decidió, y sumarle del
de sldb:

1. el paso de sugerir con Jev, como productor de `:proposed`;
2. la tabla de qué pasa con lo que sldb ya registra;
3. la regla de que dominio y rango comprueban, si JP la acepta;
4. dos clases de forma con nombre distinto, si JP la acepta.
