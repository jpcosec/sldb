# Metodología para rediseñar los comandos de sldb

Clase de página: método. Aprobada por JP el 2026-11-30. No se aplica todavía: es una tarea para
cuando el refactor a módulos esté listo. Mientras tanto no se toca la taxonomía ni la CLI.

## Contexto

sldb tiene cuatro caras que crecieron sin plan común: `sldb.api` (196 nombres), la CLI (151
comandos), `sldb serve` (57 rutas) y `sldb mcp` (16 herramientas). El PR #6 las inventarió en
`docs/architecture/command-taxonomy.md` y propuso bajar la CLI a unos 122 comandos. Eso ordena
lo que hay, no lo rediseña.

JP, 2026-11-30:

- El code mode de fastmcp y el payload JSON para documentos y modelos pueden achicar esto de
  verdad: quedan operaciones primitivas, y lo compuesto lo escribe el agente como código.
- Fuera de eso quedan tres grupos: instalación y salud (van a setup o make), operación (doctor,
  mutaciones, git: ordenar por un lado, automatizar por otro) y búsqueda (hoy no se usa bien).
- La CLI no se reutiliza: se rediseña entera.
- Se hace después del refactor, en concordancia con kimun y con apoyo del concilio.
- Ahora solo se define la metodología. Se aplica cuando el refactor esté listo.

## Cuándo se aplica

Cuando se cumplan las cuatro:

- el diseño del modelo semántico del grafo está hecho y comparado con el de kimun (JP,
  2026-11-30: va antes de los comandos y después del refactor). Los sustantivos del catálogo
  salen de sus clases;
- el reparto de archivos por módulo está revisado (`contracts/modulos_por_revisar.toml` vacío);
- existe el test de uso completo de la CLI (cumplido: `test/bases/sldb/cli/test_cli_full_use.py`, PR #12,
  `3012b9591`). Nombra operaciones canónicas y un solo dict, `OPS`, sabe cómo las escribe la
  CLI de hoy: al cambiar de cara se cambia `OPS` y las propiedades quedan. Es la línea base;
- kimun tiene publicado su catálogo de operaciones (`kimun.ops`).

## Qué se usa como insumo

| Insumo | Dónde | Para qué |
|---|---|---|
| Inventario de las cuatro caras | `docs/architecture/command-taxonomy.md` | la lista de lo que hay que clasificar |
| Estructuras del spec | `docs/spec/estructuras.md` | el vocabulario: los sustantivos |
| Módulos | `docs/spec/mecanismos/modulos.md` | quién sirve cada operación |
| Criterios | `docs/spec/principios/criterios.md` | qué rechaza cada principio |
| ADR de fastmcp | `docs/architecture/one-command-taxonomy-served-by-fastmcp.md` | la decisión ya aceptada |
| Catálogo de kimun | repo kimun, `kimun.ops` y su code mode | la otra columna |

## Paso 1. Derivar el catálogo desde el spec, sin mirar las caras

Las operaciones salen de las estructuras, no de los nombres de hoy. Para cada sustantivo del
spec (nodo, relación, hecho, ancla, proyección, modelo, regla, acción, store) se pregunta qué
verbos admite: crear, leer, cambiar, declarar retirado. Más una sola navegación (partir de una
dirección, seguir relaciones, filtrar) y las operaciones sobre el store entero.

Sale una tabla corta de primitivas candidatas. Se hace antes de mirar el inventario, para que el
inventario no la contamine.

## Paso 2. Clasificar cada entrada del inventario

Cada nombre de las cuatro caras va a una sola de seis cajas. Se decide con preguntas, en orden;
la primera que se cumple gana.

| Caja | Pregunta | Destino |
|---|---|---|
| Muere | ¿Es alias, duplicado, retirado o existe solo por compatibilidad? | se borra |
| Instalación y salud | ¿Prepara o revisa la máquina o el repo, y no habla del grafo? | fuera de la CLI: setup o make |
| Operación | ¿Mantiene el store andando (doctor, migrar, reparar, git) y no es algo que un usuario quiera decir? | lista aparte, paso 5 |
| Búsqueda | ¿Encuentra cosas por texto, parecido o patrón? | lista aparte, paso 6 |
| Composición | ¿Se puede escribir como código que solo llama primitivas del paso 1? | no es comando; queda como receta de ejemplo |
| Primitiva | Lo que queda | entra al catálogo |

Primera pasada con Jev (`typesafe_sdk`, una `Choice` de seis opciones por entrada), como se hizo
con el reparto de archivos. Lo que Jev no clasifique con confianza de 0,7 o más lo reviso yo.

Si una entrada cae en Primitiva y no estaba en la tabla del paso 1, es una de dos cosas: le
falta algo al spec, o no es primitiva. Se anota y se resuelve; no se agrega en silencio.

## Paso 3. El contrato de cada primitiva

Una ficha por operación, con el 5W1H+ que ya usa el spec:

- nombre (`sustantivo_verbo`) y módulo que la sirve;
- efecto: lee, escribe, o toca el afuera;
- entrada: un JSON con esquema. Sin flags por campo;
- salida: un JSON con esquema, que dice hasta dónde miró (principio 8);
- errores y hallazgos que puede devolver;
- permiso, y si escribe, que pasa por proponer, comprobar y escribir (nivel 2 del spec);
- de qué principio cuelga.

Una operación que no se puede llenar así no está lista para entrar.

## Paso 4. Probar el catálogo escribiendo los usos reales

El catálogo se prueba, no se discute. Se toman los usos reales:

- el flujo de escritura de 25 pasos y las 17 lecturas del test de uso completo;
- lo que llaman deskops, specIR y graph_ui (por grep de sus imports y sus llamadas a la CLI);
- los cinco usos del whitepaper (`principios/README.md`, "Para qué se usa").

Cada uno se escribe como código que solo llama primitivas, como lo haría un agente en code mode.

- Un uso que no se puede escribir: falta una primitiva.
- Una primitiva que ningún uso llama: candidata a salir.
- Un uso que necesita más de unas pocas llamadas para algo frecuente: candidato a receta, no a
  comando nuevo.

## Paso 5. Operación: ordenar y automatizar

Para cada entrada de la caja Operación se contesta:

1. ¿Qué estado del store la hace necesaria? (clasificado como hecho, reparable o error, según
   `docs/spec/mecanismos/estado-y-git.md`)
2. ¿Se puede disparar sola? Si sí, es un hook (`abiertos/hooks.md`): disparador, condición,
   efecto. Deja de ser comando.
3. Si no se puede, ¿qué decisión humana necesita? Queda como comando, con esa decisión dicha.

Las mutaciones que hoy no están claras se resuelven aquí: o son una primitiva de escritura, o
son una reparación, o mueren.

## Paso 6. Búsqueda: medir antes de diseñar

La búsqueda no se rediseña por inventario. Primero se mide:

- qué comandos de búsqueda existen y cuáles se llaman de verdad (transcripts de agentes,
  `.deskops.log`, los consumidores);
- en qué casos el agente termina usando `grep` en vez de sldb, y por qué.

Con eso se decide cuánto de la búsqueda es navegación del grafo (ya cubierta en el paso 1) y
cuánto es búsqueda por texto o parecido, que es otra cosa y puede ser una librería.

## Paso 7. Cruce con kimun

Una tabla con una fila por primitiva y dos columnas: cómo se llama y qué recibe en sldb, y en
kimun. La columna de kimun la llena su agente, por herdr. Tres resultados posibles por fila:
está en los dos, solo en sldb, solo en kimun.

La meta es un catálogo que valga para los dos motores. Donde difieran, se anota la diferencia y
quién se mueve; no se decide en esta etapa cuál motor queda.

## Paso 8. Concilio

Los tres agentes del concilio trabajan por separado, con la memoria limpia:

- cada uno clasifica una muestra del inventario con las preguntas del paso 2. Donde no
  coincidan, la pregunta está mal escrita y se corrige;
- cada uno intenta romper el catálogo: buscar un uso razonable que no se pueda escribir con las
  primitivas.

Un agente nuevo, sin contexto, recibe solo el catálogo y tiene que resolver tres tareas reales.
Es una medida de si el catálogo se entiende, no una meta a la que ajustarlo.

## Paso 9. Salida

- El catálogo de primitivas con sus fichas, como datos declarados y no como tabla Markdown.
- Las cuatro listas: instalación y salud, operación (con qué pasa a hook), búsqueda, y lo que
  muere.
- Las recetas: las composiciones frecuentes escritas como código de ejemplo.
- El número: cuántas entradas había y cuántas primitivas quedan.

JP aprueba el catálogo. Recién ahí se crean tareas en el desk: servidor fastmcp con el catálogo,
code mode encendido, CLI nueva como cliente, y borrado de lo viejo.

## Reglas del método

- Que un comando exista o que alguien lo use no es razón para conservarlo.
- No hay compatibilidad hacia atrás. Los consumidores se actualizan.
- Durante la metodología no se implementa nada.
- La CLI para personas es un cliente del mismo catálogo, con pocos nombres. No define operaciones.
- Una idea que le gusta a JP no es una decisión: lo que salga del concilio vuelve a JP.
