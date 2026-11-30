# Revisión de los módulos del kernel, etapa 2 (Claude)

Módulos a fondo: Consulta, Sostén, Acción. Compila (`lake build`, 48 trabajos). Las
implementaciones tramposas las escribí en archivos aparte, que borré; las que digo "compila"
las comprobé. Hice `git pull`: ya estaba al día.

## Consulta

**1. Fronteras.**
- Hace lo que `modulos.md` no le da: `Lenguaje.guardada`, `declarada`, `eje` y
  `cruce_de_declarados` dicen *cómo un nodo lleva una consulta*. Eso es la mitad de "qué hace de
  un nodo una regla" y lo usa Acción. Y `estructuras.md` pone "Eje" fuera del núcleo.
- Le falta "un solo lenguaje": el contrato acepta cualquier `Lenguaje Q α` y un motor es de uno.
  Acción usa uno que entrega `Sujeto`, el ejemplo de Sostén otro que entrega `Ident`. No hay forma
  de preguntar a la vez por lo hallado en el grafo y por el estado de Sostén.
- Imports: Grafo, `P8_Consulta`, `P7_NadaSeBorra`. No importa Sostén, pero la regla `revisarSueltos`
  de Acción necesita un lenguaje cuyo `modelo` llama a `g.estado`. El lenguaje depende de Sostén y
  el import no lo dice, porque `modelo` es una función libre de Lean.

**2. Implementación tramposa (compila).** Un motor sobre `Grafo × Bool`: tras `preparar` responde
exacto *una* pregunta y después `{[], parte ["agotado"]}` (y `noSeMiro` al evaluar). Cumple todas
las leyes. Ninguna lo frena: `listo` lo define el motor, nada dice que preguntar lo conserva, y
`todo_es_todo` y `nada_es_nada` solo hablan de `todo` y `nada`; `parte` no tiene ley.
`preguntar_no_cambia_la_respuesta` queda vacío (nunca dice `todo` dos veces). Además
`Lenguaje.Bien` lo cumple un lenguaje cuyo modelo siempre responde `{[], parte []}` (compila): el
contrato vale lo que valga el oráculo.

**3. No se puede comprobar con un test.**
- `listo`: un test no lo ve. Solo se puede "preparar y preguntar una vez", que es justo lo que el
  motor tramposo pasa.
- `L.modelo` de un lenguaje real (Datalog) no existe en Lean: solo el ejemplo `etiquetados`.
  Comparar contra el modelo es escribir el lenguaje dos veces.
- `ver` exige volcar el grafo con `reloj` y `siguiente`, que ni kimun ni sldb tienen.
- `no_inventa` y `todo_es_todo` valen en todo estado: un test solo muestrea.

**4. Spec contra Lean.**
- consulta.md: "Dos respuestas son iguales si tienen los mismos elementos". `MismosElementos`
  ignora las repeticiones: un motor puede entregar cada hallazgo diez veces.
- consulta.md "No dispara nada": en Lean es solo `ver` sin cambio, no hay ley propia.
- Lean sin spec: `porNodo`, `Ejemplo.etiquetados`.

**5. Decisiones sin decir.**
- `guardada` toma el texto declarado más nuevo *que el lenguaje sabe leer*. Si alguien declara
  un texto ilegible, se salta y vuelve la consulta vieja sin avisar.
- Un nodo no marca qué texto es consulta: cualquier nota declarada que el lenguaje lea es una
  consulta (y para Acción, una regla).
- Un motor tiene un solo lenguaje, y preguntar devuelve estado (cachés).

## Sostén

**1. Fronteras.**
- md: depende de Grafo, Consulta y Anclaje. Lean: Consulta solo entra por `C.listo` en `Cumple`.
  Sostén no pregunta nada por Consulta: calcula directo sobre `G.ver s`. Anclaje no se importa y el
  archivo lo dice, pero `caido` lee `anclas` y los hechos `.cambio` que escribe Anclaje, y esas
  piezas están dentro de Grafo. Los imports dicen la verdad de lo que importan, no de la
  dependencia real: Grafo (con todo lo de Anclaje metido) y una bandera de Consulta.
- Define "se sostiene" con una base: un nodo sin apoyos y que no cayó. Un nodo creado de la nada,
  sin ancla ni nada observado, es una base perfecta: toda cadena que llega a él queda `firme`.
- md "firme, movido o suelto": Lean tiene cuatro estados (`sinApoyos`) y una `Cuenta` de cinco.

**2. Implementación tramposa (compila).** El mismo motor "de una vez", pegado a la bandera de
Consulta: `dependeDe` y `dependientes` con `parte ["agotado"]` y `estado` con `noSeMiro` salvo
justo después de `preparar`. Cumple. `Respuesta.Fiel` no obliga nada con `parte`, y las leyes
`listo_*` valen solo cuando el `listo` que define el motor de Consulta lo dice.

Segunda trampa, sin escribir código: Anclaje que nunca llama a `comprobar` más un Sostén exacto
dan "todo firme", y cumplen los dos contratos. "Nunca comprobado", "comprobado igual" y
"comprobar falló" (`noSePudo` no deja nada) se ven igual. `firme` quiere decir "nadie notó nada".
Ninguna ley mira cuánto hace que se observó.

**3. No se puede comprobar con un test.**
- `listo_*`: depende del `listo` de Consulta, que el test no ve.
- `estado_se_rehace_igual` (borrar o rehacer lo calculado no cambia el estado): Sostén no guarda
  nada calculado. Con un motor así la ley es trivial; solo dice algo si se guarda el estado como
  hecho (abierto en el md).
- `estado_cierto` y `dependeDe_fiel`: sí se comparan, pero exigen volcar el grafo entero.

**4. Spec contra Lean.**
- md "Dos apoyos que dependen de lo mismo caen juntos". `caen_juntos` solo prueba el caso en
  estrella: cada apoyo del nodo se apoya en `x` y solo en `x`. Un rombo con ramas distintas hacia
  `x` no está cubierto, aunque las definiciones lo implican.
- md "se retira la única relación de apoyo hacia algo caído: queda sin apoyos". Es lo que
  `retirar_ultimo_apoyo` prueba, y también es una manera de borrar una duda: un solo retiro
  deja un nodo "sin certeza que medir" en vez de suelto.
- md "Qué garantiza: un cambio no se lo lleva todo" está respaldado por `fuera_no_se_entera`, que
  es solo que `dependientes` sea fiel. La localidad de los estados no está probada (md lo dice).
- Lean sin spec: `Dictamen.sabido e cayo`, `estado_correcto` y la lista de aristas `alc`.

**5. Decisiones sin decir.**
- "Cayó" es: ancla con cambio notado, o retirado. No incluye "comprobar falló" ni "nunca se
  comprobó".
- Retirar una relación de apoyo la saca del cálculo, y retirar un nodo lo hace caer.
- Un tipo de apoyo por pregunta: con dos tipos un nodo puede ser `firme` por uno y `suelto` por
  otro, sin regla para juntarlos.
- Una base sin evidencia sostiene (arriba).

## Acción

**1. Fronteras.**
- md: depende de Consulta y Sostén. Lean importa los dos, pero `ModuloAccion.Cumple` usa Consulta
  solo en `C.listo`, y Sostén en nada (solo el ejemplo). "La evalúa Consulta" tampoco está: la
  condición se compara contra `R.consulta.modelo`, el oráculo, no contra el motor `C`.
- Qué hace de un nodo una regla lo define Consulta (`guardada`), no Acción.
- La escritura de la regla (`OpSuma.actuar`, con `creador`, `retirado` y propuestas) vive en
  Grafo. Acción solo la llama (`actuarSobre`). La regla "no actúa si no hay quién la creó" es
  semántica de Acción dentro del módulo de abajo.
- Le falta de lo asignado: "cuando algo ocurre". No hay disparador, solo "ejecutar ahora". Y no
  toca Puertos: no hay nada afuera.

**2. Implementaciones tramposas (compilan).**
- *Spammer.* `ejecutar` repite la lista de sujetos `n+1` veces. `con_regla` pide `∃ ss` con cada
  elemento hallado por la condición, pero no pide que `ss` no repita: `n+1` propuestas idénticas
  por sujeto, salvo la fecha, cumplen el contrato para cualquier `n`.
- *Con mundo.* Estado `Grafo × Nat` donde el contador es "lo que se hace afuera". `ejecutar`
  suma un millón al contador y aplica la regla igual. Cumple, porque `ver` no ve el contador.
  Ninguna ley dice nada de los efectos que no son hechos del grafo: el único módulo que "hace
  algo" puede borrar archivos al ejecutar una regla y cumplir.
- *Una vez.* Mismo truco de la bandera: `listo_actua` y la tercera cláusula de `con_regla` solo
  valen en un estado listo.
Lo que descarta: `sin_regla` (no actúa sin regla), `hecho_ajeno_no_cumple` (un hecho que no es
propuesta del creador sobre lo hallado) y `nuncaActua_no_cumple`.

**3. No se puede comprobar con un test.**
- `con_regla` compara `ver` con `actuarSobre`, que aplica una operación por sujeto. Cada una gasta
  una identidad y un instante. Un motor con una transacción por ejecución, como cualquier base de
  datos, no puede cumplirlo: el contrato impone el contador del modelo.
- El `∃ ss` obliga a un test a buscar el orden de los sujetos que da el mismo `reloj`.
- Lo que pasa fuera de `ver` no se puede comprobar.

**4. Spec contra Lean.**
- accion.md "una propuesta por cada cosa que su condición halla". Lean actúa solo sobre las que
  *existen*; las demás se pierden sin aviso.
- accion.md "lo que la regla propone sobre cada caso": `R.dice q` es un solo texto para todos los
  casos, no depende del sujeto.
- accion.md "Una regla en duda sigue actuando" y el estado de la regla: está dicho, con una
  decisión pendiente, pero el contrato ni siquiera pregunta a Sostén por la regla.

**5. Decisiones sin decir.**
- Cualquiera puede ejecutar una regla ajena: firma el creador, no quien la dispara. Más el
  spammer, la firma de una persona se usa para cualquier cantidad.
- Cualquier nodo con `.existe` declarado tiene creador, incluidos los anclados: toda nota
  legible como consulta es una regla (ver Consulta, punto 5).
- La regla puede proponer sobre cualquier sujeto, incluida otra regla o ella misma. No hay
  compuertas (abierto en el md).
- Una regla no puede observar ni calcular: se quitó `Efecto`, que `hooks.md` sí nombra.

## 6. Los nueve contratos entre sí

**Tipos duplicados.**
- "No pude mirar" se dice de cuatro formas: `Lectura` (Puertos) y `Leido` (Anclaje, ya en el
  README), `Alcance.nada` (P8/Consulta), `Evaluacion.noSeMiro` y `Dictamen.noSeMiro` con motivos
  como `List String`, y `InformeDeLectura` en Hallazgos. `Respuesta.Fiel` (Sostén) es
  `Consulta.Honesta` con otro nombre. `Parte` existe en Puertos y en Árboles.
- Hallazgos no lo importa ningún contrato. Es "lo más estable" según `modulos.md` y nadie lo usa:
  los motivos de Consulta, Sostén y Acción son texto libre.

**Operaciones definidas dos veces o en el lugar equivocado.**
- `Op` (en `Operaciones.lean`, antes de todos los módulos) trae `anclar`, `reanclar`,
  `notarCambio`, `actuar`, `aceptar`, `recalcular`. Grafo "no conoce fuentes" (`modulos.md`) y su
  modelo trae contenido, huella y regla. Anclaje solo devuelve `Option Op`, y su archivo admite
  que decidir "misma huella no es cambio" es de Grafo.
- `pedir` (Nivel 2, que usa Proyección) y la regla guardada de Acción son dos caminos de escritura
  con comprobaciones distintas; Acción dice que falta unirlos.
- `Calculo` lo exige `recalcular` y ningún módulo lo entrega: ni Sostén ni Consulta guardan nada
  calculado.
- Tiempo e identidad: Grafo lleva su `reloj` y `siguiente`; Puertos tiene `PuertoReloj` y
  `PuertoIdentidades`. Dos fuentes de verdad sin relación.
- Lo de afuera llega de tres maneras (`Afuera`/`Entorno` en Anclaje, `Entorno D` en Proyección,
  "texto ya leído" en Árboles), sin ningún tipo de Puertos que las una.

**Algo que un módulo necesita y nadie entrega.**
- Quién llama a `comprobar` y quién dispara una acción. Anclaje espera que lo llamen y Acción solo
  tiene "ejecutar ahora". Nadie cierra el ciclo sentir, bajar, actuar.
- Una forma de preguntar por el estado de Sostén desde una condición. Hoy lo hace el ejemplo
  llamando a `g.estado` dentro de `modelo`. O Consulta depende de Sostén, o el estado se guarda
  como hecho calculado (abierto).
- Una sola bandera `listo` (la de Consulta) gobierna a Sostén y a Acción. Si hay varios
  lenguajes, ¿cuál?

**Sentido contrario al orden del kernel (Puertos; Grafo; Consulta y Árboles; Anclaje;
Proyección; Sostén; Acción).**
- Grafo (2º) contiene operaciones de Anclaje (4º) y Acción (7º). Es la inversión más grande.
- Consulta (3º) necesita a Sostén (6º) para condiciones sobre estados.
- Árboles: md dice que usa Grafo, Lean no lo importa (ya en el README).
- Sostén lee la salida de Anclaje sin importarlo. Los imports de Acción y Sostén sí van en el
  sentido correcto, pero en ambos son más de lo que el contrato usa.

## 7. Principios sin módulo que los garantice

- **Principio 5, los tipos salen de lo que entró.** La columna "Principio" de `modulos.md` va de
  1 a 8 y salta el 5: los modelos quedaron fuera del kernel, y la prueba del propio documento
  ("es del kernel si al quitarlo deja de cumplirse un principio") lo contradice. Lo único
  probado es que se puede anclar sin tipos (`anclar_sin_tipos`). O el 5 no es fundante, o falta
  un módulo, probablemente el de tipos y modelos como nodos.
- **Principio 4, mitad.** "Una regla es un nodo como los demás" se cumple solo como texto
  que el lenguaje lee (decisión 16), y "el sistema también corrige" no se cumple: Acción solo
  propone y ningún módulo deja que una regla cree un nodo.
- **Principio 7, mitad.** Nadie garantiza que un cambio de afuera *se note*: no hay quién
  llame a `comprobar`, ni edad de la observación (ver Sostén, punto 2).
