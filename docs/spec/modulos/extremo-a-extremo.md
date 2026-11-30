# De extremo a extremo

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del sistema, no del código de hoy.
Una forma de comprobarlo está en `docs/spec/lean/SldbSpec/Sistema.lean`.

## Qué es

Cada módulo cumple su contrato por separado. Eso no alcanza: se puede aprobar los nueve
contratos uno por uno y que nunca se edite una sección. Esta página dice lo que tiene que
valer cuando los módulos trabajan juntos.

Un invariante de aquí es una frase que se comprueba con entradas y salidas del sistema entero:
un disco, un grafo y una secuencia de operaciones de varios módulos. No agrega ninguna ley
nueva. Sale de los invariantes de módulo que lista debajo. Si uno no se pudiera probar,
faltaría una ley en algún contrato.

## Qué no hace

- No es un módulo. No tiene operaciones propias ni estado propio.
- No dice quién expone las operaciones ni quién las dispara. Eso es de una cara, fuera del
  kernel.

## Entradas y salidas

El sistema son los nueve módulos sobre un mismo estado del disco y un mismo estado del grafo.
Sus operaciones son las de los módulos, como conjunto cerrado.

| Operación | De qué módulo | Qué cambia |
|---|---|---|
| una operación de Grafo | Grafo | el grafo |
| anclar, notar un cambio, anclar de nuevo | Anclaje | el grafo |
| editar | Proyección | el disco y el grafo, juntos o ninguno |
| ejecutar una regla | Acción | el grafo: solo propuestas |
| preguntar, evaluar, preparar | Consulta | nada de lo que se ve |
| estado, de qué depende, quiénes dependen | Sostén | nada de lo que se ve |
| el afuera cambia | nadie: pasa sin pedir permiso | el disco |

## Qué necesita de otros

Todo. Cada invariante lista los invariantes de módulo de los que depende.

## Invariantes

En `En Lean:` los nombres son de `Sistema.lean`. Todos toman implementaciones de los módulos
que cumplen sus contratos (`Sistema.Cumple`) y no usan nada más.

- **E2E-1.** Si se ancla una parte de un archivo, el archivo cambia en esa parte de modo que la regla observa otra cosa, y se pide notar el cambio, entonces: el nodo queda como cambiado afuera y caído; todo lo que alcanza al nodo por apoyos queda en duda; y todo nodo que no tiene camino hasta él queda en el mismo estado que tenía.
  - Cómo se comprobaría: **por propiedad**. Se arma un archivo con dos partes y un grafo con apoyos hacia una de ellas y sin apoyos hacia la otra; se ancla, se cambia el archivo, se nota, y se pregunta el estado de cada nodo antes y después.
  - En Lean: teorema `Sistema.e2e_1`.
  - Depende de: ANC-1, ANC-4, ANC-14, ANC-15, ANC-29, ANC-31 (anclar, comprobar y notar); SOS-3, SOS-6 (caer y estar en duda); SOS-20 (el estado es local); GRA-2 (lo que queda en el grafo).
- **E2E-2.** Si un nodo está anclado a una parte y el archivo cambia de modo que lo que su "dónde" halla sigue teniendo un contenido en que la regla observa lo mismo, pedir notar el cambio deja lo que se ve del grafo exactamente igual y reporta "no hacía falta".
  - Cómo se comprobaría: **por propiedad**. Se ancla una parte, se cambia otra parte del archivo, se nota, y se compara lo que se ve del grafo.
  - En Lean: teoremas `Sistema.e2e_2` y `Sistema.e2e_2_con_el_archivo`. El segundo lo dice con el archivo: vale si la dirección del ancla aguanta el cambio (`ModuloArboles.Aguanta`).
  - Depende de: ANC-3, ANC-19, ANC-33; ARB-5.
  - Hallazgo: que una dirección aguante un cambio en otra parte no sale del contrato de Árboles. Es una propiedad que cada lenguaje declara ("direcciones estables", `ModuloArboles.DireccionesEstables`). Con direcciones por posición, un cambio en otra parte puede mover la dirección, y entonces el sensor dice "cambió". El invariante vale para los Árboles que la cumplen.
- **E2E-3.** Si se ancla una parte y se saca el nodo por la proyección original, sale el contenido exacto que se vio.
  - Cómo se comprobaría: **por propiedad**. Se generan archivos, se ancla una parte, se saca y se compara byte a byte.
  - En Lean: teorema `Sistema.e2e_3`.
  - Depende de: ANC-1, ANC-14, ANC-20; PRO-3.
- **E2E-4.** Si se edita un nodo anclado y el archivo no cambió desde que se vio, entonces: el archivo queda con solo esa parte cambiada, y lo de antes y lo de después quedan como estaban; las demás fuentes dicen lo mismo que antes; sacar el nodo da el contenido nuevo; el nodo no queda como cambiado afuera; comprobar el ancla nueva contra el disco de después contesta "igual"; y el reporte dice "se hizo".
  - Cómo se comprobaría: **por comparación**. Se guarda el disco antes, se edita, y se compara el disco de después con el de antes parte por parte; después se comprueba.
  - En Lean: teorema `Sistema.e2e_4`.
  - Depende de: PRO-6, PRO-11, PRO-13, PRO-22, PRO-23; ANC-3, ANC-21, ANC-37; PUE-3, PUE-4; ARB-7.
- **E2E-5.** Si se edita un nodo anclado y otro cambió la misma parte, editar contesta choque con lo que hay ahora; ninguna fuente cambia; lo que se ve del grafo queda igual; y el reporte dice "no se hizo" con al menos un aviso.
  - Cómo se comprobaría: **por comparación**. Se ancla, se cambia la parte por fuera, se edita, y se comparan el disco y el grafo antes y después.
  - En Lean: teorema `Sistema.e2e_5`.
  - Depende de: PRO-7, PRO-19, PRO-20, PRO-24; PUE-1.
- **E2E-6.** Si una regla guardada en el grafo tiene una condición que halla un nodo, en un estado listo ejecutarla deja una propuesta nueva sobre ese nodo, firmada por quien creó la regla y con el texto de la regla. Y después de preguntar, evaluar o pedir un estado, los hechos del grafo son los mismos: preguntar no dispara nada.
  - Cómo se comprobaría: **por propiedad**. Se guarda una regla, se prepara, se ejecuta y se busca la propuesta; se hacen preguntas y se cuentan los hechos.
  - En Lean: teorema `Sistema.e2e_6`.
  - Depende de: ACC-2, ACC-7, ACC-10, ACC-13; CON-10, CON-11, CON-15; SOS-15.
- **E2E-7.** En cualquier secuencia de operaciones de cualquier módulo, cambie como cambie el afuera entre medio, ningún hecho observado o declarado se pierde y ningún nodo se pierde; y en cada operación, todo nodo nuevo lleva una identidad que no era de ningún nodo ni de ninguna relación.
  - Cómo se comprobaría: **por propiedad**. Se generan secuencias mezclando operaciones de todos los módulos y cambios del disco; después de cada una se revisa que todo hecho observado o declarado y todo nodo de antes siguen, y que cada nodo nuevo tiene una identidad que no estaba. Un test ve secuencias finitas, no todas.
  - En Lean: teoremas `Sistema.e2e_7` y `Sistema.e2e_7_paso`, sobre el conjunto cerrado `Sistema.OpSistema`. El teorema `Sistema.paso_avanza` usa cada ley de cada contrato que dice qué queda en el grafo.
  - Depende de: GRA-2, GRA-25, GRA-26, GRA-27; ANC-1, ANC-2, ANC-11, ANC-12, ANC-16, ANC-18, ANC-24, ANC-31 a ANC-34; todos los de Proyección que dicen qué deja editar (PRO-5 a PRO-10, PRO-18, PRO-21, PRO-22); ACC-1, ACC-2, ACC-3; CON-15; SOS-15.
- **E2E-8.** Después de borrar lo calculado, o de rehacerlo con cualquier cálculo: lo observado, lo declarado, lo propuesto y las relaciones son los mismos; las anclas son las mismas; los nodos caídos son los mismos; el estado de cada nodo es el mismo; y Sostén contesta el mismo estado.
  - Cómo se comprobaría: **por comparación**. Se hacen las preguntas, se limpia o se rehace, se hacen de nuevo y se comparan las respuestas.
  - En Lean: teorema `Sistema.e2e_8`.
  - Depende de: GRA-2, GRA-18, GRA-19; ANC-29, ANC-38; SOS-11, SOS-19; CON-12.
- **E2E-9.** Ningún "no se hizo" ni "no se pudo mirar" queda sin un aviso que diga por qué: toda operación de Grafo, Anclaje, Proyección y Acción reporta bien; comprobar, evaluar y el estado de un nodo contestan lo que vieron o traen al menos un aviso; toda respuesta de Consulta y de Sostén trae un aviso por cada cosa que dice que quedó sin mirar; y cualquiera de esas operaciones, expuesta con cualquier política del store, da un informe en que un "no se hizo" trae su hallazgo y un error la detiene.
  - Cómo se comprobaría: **por propiedad**. Se provoca cada forma de no poder (fuente ilegible, regla desconocida, choque, nodo sin ancla, autor que es un cálculo, condición que no se puede mirar, puerto que no puede escribir) y se revisa que el reporte traiga un aviso con texto.
  - En Lean: teoremas `Sistema.e2e_9_operaciones`, `Sistema.e2e_9_lecturas` y `Sistema.e2e_9_expuesto`.
  - Depende de: HAL-18, HAL-29, HAL-31, HAL-33, HAL-37; GRA-34; ANC-35, ANC-36; PRO-19; ACC-14; CON-18, CON-19; SOS-17, SOS-18.

### Pendiente

- **E2E-10.** Pendiente de decisión. Anclar un documento entero con sus partes y recuperarlo por su estructura: entero, o por secciones.
  - No tiene invariante todavía. Es una decisión de JP, con dos salidas, y aquí no se elige:
    1. **Relaciones de estructura entre nodos.** Ingresar un documento es una secuencia de operaciones: un anclar por parte y después relacionar, con un tipo de estructura que el núcleo no nombra y con autor en quien ingresa. Falta decir dónde va el orden.
    2. **La estructura dentro del nodo.** Un anclaje sigue creando un solo nodo, y ese nodo lleva la estructura como información suya.
  - Con cualquiera de las dos, lo que hay que guardar es lo que Árboles dice de los hijos de una parte: qué contiene a qué y en qué orden (ARB-3, ARB-4).

## Implementaciones que no cumplen

Las que el concilio mostró que cumplían los nueve contratos por separado, y que ya no pasan:

- El Anclaje que nunca ancla, con un entorno que no reconoce ninguna dirección: E2E-1, E2E-3. Leer un "dónde" es de Árboles y tiene ley de ida y vuelta (ARB-18, ANC-39).
- La que escribe el archivo y deja el ancla en lo viejo: E2E-4. Un cálculo no edita (PRO-18), y si se escribe el nodo queda anclado de nuevo (PRO-13).
- La que escribe y deja la parte donde el próximo comprobar no contesta "igual": E2E-4. Editar verifica antes de escribir (PRO-22).
- La que nota por la huella y calla un cambio con la misma huella: E2E-1. Notar sigue a comprobar (ANC-19).
- La que no dice por qué no pudo: E2E-9.

Las que siguen pasando:

- Un motor de Consulta que responde bien una sola vez después de preparar y después dice "una parte": cumple, porque "listo" lo define el motor y nada dice que preguntar lo conserva. Afecta a E2E-6, que pide un estado listo.
- Una Acción que repite la lista de sujetos y deja varias propuestas iguales por cada uno: cumple ACC-2. E2E-6 dice que hay una propuesta, no que hay una sola.
- Un Anclaje al que nadie le pide notar: cumple todo, y Sostén dice "firme" de algo que nunca se comprobó. Ningún invariante dice quién pide comprobar ni cuándo.
- Lo que una operación hace fuera de lo que se ve del grafo y del disco no lo ve ningún invariante.

## Decisiones pendientes

- **El documento con partes** (E2E-10): relaciones de estructura entre nodos, o la estructura dentro del nodo.
- **Direcciones estables** (E2E-2): si el kernel las exige a todo Árboles, o si es una propiedad que cada lenguaje declara. Fijado así en esta etapa, lo confirma JP: cada lenguaje la declara.
- **La forma de la equivalencia salvo renombrar** (decisión 25 de `docs/spec/lean/README.md`): E2E-7 y E2E-8 hablan de lo que se ve salvo el orden y los contadores.

## Abierto

- **Comparar corridas enteras.** E2E-7 vale paso a paso sobre lo que el motor deja ver. No está probado que la corrida entera de un motor sea equivalente, salvo renombrar, a la del modelo (ver `docs/spec/modulos/grafo.md`, "Abierto").
- **El ciclo completo.** Nada une comprobar con ejecutar: que un cambio afuera termine en una propuesta de una regla depende de quién pide notar y quién ejecuta, y eso no tiene dueño.
- **Guardar.** Ningún invariante dice que lo que se ve quedó guardado en el motor de base de datos.
- **Varios stores.**
