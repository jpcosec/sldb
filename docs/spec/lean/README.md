# El spec de sldb en Lean

Estado: cuarta versión, después de tres revisiones del concilio y de integrar los contratos
de módulo. Sin revisar por JP. Fecha: 2026-11-30. Lean 4.36, sin dependencias.

Traduce por partes los niveles 1, 2 y 3 del spec (`docs/spec/principios/fundamentos.md`,
`docs/spec/principios/README.md`, `docs/spec/estructuras.md`). Cada archivo cita la frase del
spec que traduce.

## Cómo se corre

```sh
export PATH=$HOME/.elan/bin:$PATH
cd docs/spec/lean
lake build
```

Si compila, todas las demostraciones valen. No hay ningún `sorry`. Son 458 teoremas: 96 del spec general, 345 de los contratos de módulo y 17 del sistema.

## Cómo está armado

- **Un modelo de referencia.** `Basico.lean` define las piezas y `Operaciones.lean` el conjunto
  cerrado de operaciones (`Op`). Es el modelo del módulo Grafo y nada más: nodos, relaciones,
  hechos, identidad y reloj. Todo lo que le pasa al grafo es `Grafo.paso`. Por eso "ninguna
  operación hace tal cosa" es un teorema sobre todas, no sobre una lista escrita a mano.
- **Lo de otros módulos, en su módulo.** El ancla y sus operaciones son de Anclaje
  (`Modulos/AnclajeModelo.lean`). "Una regla actúa" es de Acción (`Modulos/Accion.lean`).
  Apoyarse, caer y estar en duda son de Sostén (`Modulos/Sosten.lean`). Se definen como
  secuencias de operaciones de Grafo. Para Grafo, lo que otro módulo guarda es una carga que
  no lee.
- **Invariantes.** `Pasos.lean` prueba que todo paso conserva un grafo bien formado. Los
  archivos `P1` a `P8` prueban, cada uno, algo que ningún paso rompe.
- **Salvo renombrar.** `Equivalencia.lean` dice cuándo dos grafos son el mismo salvo las
  identidades, el reloj y el orden de las listas, y qué se conserva por eso.
- **Contratos.** Para la proyección a texto y la consulta no hay un modelo único. Ahí se fija
  qué tiene que cumplir cualquiera.

No es cómo se implementa sldb ni kimun. Es contra qué se compara una implementación.

| Archivo | Parte del spec | Qué fija | Teoremas |
|---|---|---|---|
| `SldbSpec/Basico.lean` | estructuras: nodo, relación, hecho, carga | las piezas; qué es un grafo bien formado, y su parte de estructura | 0 |
| `SldbSpec/Operaciones.lean` | nivel 2 | las operaciones de Grafo, como conjunto cerrado | 0 |
| `SldbSpec/Pasos.lean` | (base) | todo paso conserva un grafo bien formado; la estructura se conserva con cualquier identidad libre; cómo termina una operación | 18 |
| `SldbSpec/Equivalencia.lean` | (base) | el mismo grafo salvo renombrar; qué se conserva y qué no | 15 |
| `SldbSpec/P1_Relaciones.lean` | principio 1 | toda relación la declaró alguien; "es la misma que" solo se declara | 4 |
| `SldbSpec/P2_Proyeccion.lean` | principio 2 | contrato: lo conservado se recupera leyendo solo el texto; la exacta distingue grafos | 9 |
| `SldbSpec/P3_Identidad.lean` | principio 3 | ningún paso quita un nodo ni reutiliza una identidad; qué dejan crear un nodo y anotar | 10 |
| `SldbSpec/P5_Tipos.lean` | principio 5 | relacionar no toca otro tipo. Lo demás no es del kernel | 1 |
| `SldbSpec/P6_Autoria.lean` | principio 6 | ningún paso deja una declaración de un cálculo; aceptar no reescribe la propuesta | 10 |
| `SldbSpec/P7_NadaSeBorra.lean` | principio 7 | ningún paso quita lo observado ni lo declarado; lo calculado se rehace igual | 13 |
| `SldbSpec/P8_Consulta.lean` | principio 8 | consulta honesta; el cruce de ejes es honesto y no depende del orden | 7 |
| `SldbSpec/Nivel2_Edicion.lean` | nivel 2: editar | proponer, comprobar, escribir; fusión sobre la versión vista | 9 |

Dos archivos del spec general ya no existen, porque su contenido era de un módulo:

| Estaba en | Qué decía | Dónde quedó |
|---|---|---|
| `P3_Identidad.lean`, segunda mitad | anclar crea un nodo; notar un cambio solo observa; sin ancla no se siente; no hay reconexión sola; ningún paso quita un ancla; no hay observación sin sensor; anclar de nuevo | `SldbSpec/Modulos/AnclajeModelo.lean` |
| `P4_Accion.lean` (borrado) | la regla es un nodo; la acción la firma quien creó la regla; una regla retirada no actúa | `SldbSpec/Modulos/Accion.lean` |
| `P7_Sosten.lean` (borrado) | apoyarse, alcanzar, caer, estar en duda; un cambio baja por los apoyos y es local | `SldbSpec/Modulos/Sosten.lean`. "Movido" (un ancla notó un cambio) pasó a `SldbSpec/Modulos/AnclajeModelo.lean` con el nombre "cambió afuera" |
| `P1_Relaciones.lean`, un teorema | anclar dos veces lo mismo da dos nodos | `SldbSpec/Modulos/AnclajeModelo.lean` |
| `P5_Tipos.lean`, un teorema | se puede anclar sin tipos | `SldbSpec/Modulos/AnclajeModelo.lean` |

Principio por principio, dónde quedó:

| Principio | Dónde |
|---|---|
| 1, el valor sale de las relaciones | `P1_Relaciones.lean`; `Modulos/AnclajeModelo.lean` (anclar igual no une) |
| 2, signo y símbolo | `P2_Proyeccion.lean`; `Modulos/Proyeccion.lean`, `Modulos/Arboles.lean` |
| 3, adentro y afuera | `P3_Identidad.lean` (identidad); `Modulos/AnclajeModelo.lean`, `Modulos/Anclaje.lean` (sensores); `Modulos/Puertos.lean` |
| 4, el sistema actúa | `Modulos/Accion.lean` |
| 5, los tipos salen de lo que entró | no es del kernel. `Modulos/AnclajeModelo.lean` prueba que para entrar no se exige un tipo |
| 6, todo lo dicho es dicho por alguien | `P6_Autoria.lean` |
| 7, saber algo es poder sostenerlo | `P7_NadaSeBorra.lean`; `Modulos/Sosten.lean` |
| 8, se consulta, no se contempla | `P8_Consulta.lean`; `Modulos/Consulta.lean`, `Modulos/Hallazgos.lean` |

## El sistema

`SldbSpec/Sistema.lean` toma implementaciones de todos los módulos que cumplen sus contratos
(`Sistema.Cumple`) y prueba los invariantes de extremo a extremo, E2E-1 a E2E-9
(`docs/spec/modulos/extremo-a-extremo.md`). No agrega ninguna ley. Son 17 teoremas.

| Invariante | Teorema | Estado |
|---|---|---|
| E2E-1, un cambio afuera llega, baja y es local | `Sistema.e2e_1` | probado |
| E2E-2, un cambio en otra parte no hace nada | `Sistema.e2e_2`, `Sistema.e2e_2_con_el_archivo` | probado, con la condición de que la dirección aguante el cambio; eso no sale del contrato de Árboles |
| E2E-3, lo que entró sale igual | `Sistema.e2e_3` | probado |
| E2E-4, editar cambia solo esa parte y después comprobar dice "igual" | `Sistema.e2e_4` | probado |
| E2E-5, si otro cambió la misma parte hay choque y no pasa nada | `Sistema.e2e_5` | probado |
| E2E-6, una regla guardada propone; preguntar no dispara | `Sistema.e2e_6` | probado |
| E2E-7, nada firme se pierde y ninguna identidad se reutiliza | `Sistema.e2e_7`, `Sistema.e2e_7_paso` | probado, sobre el conjunto cerrado `Sistema.OpSistema` |
| E2E-8, lo calculado se borra y se rehace y nada cambia | `Sistema.e2e_8` | probado |
| E2E-9, ningún "no se hizo" sin su porqué | `Sistema.e2e_9_operaciones`, `Sistema.e2e_9_lecturas`, `Sistema.e2e_9_expuesto` | probado |
| E2E-10, el documento con partes | no hay | pendiente de decisión de JP |

## Los módulos del kernel

Cada módulo tiene su spec en `docs/spec/modulos/` y su contrato en `SldbSpec/Modulos/`.

Un contrato y un import son cosas distintas. El contrato dice qué promete un módulo en su
frontera y qué da por cumplido de otros para poder prometerlo. Un import dice qué archivo
necesita a cuál para compilar. Aquí los imports entre archivos de Lean son cómo está ordenado
el texto del spec: no son la dependencia entre módulos, y no dicen nada de quién importa a
quién en el código.

La dependencia que importa es la de la tercera columna: qué contratos de otros módulos
aparecen como hipótesis en el contrato de este. Ahí se lee, por ejemplo, que lo que promete
Sostén vale sobre cualquier Grafo y cualquier Consulta que cumplan lo suyo, sin saber cómo
están hechos.

| Módulo | Contrato | Da por cumplido el contrato de | Recibe de afuera, como parámetro |
|---|---|---|---|
| Puertos | `SldbSpec/Modulos/Puertos.lean` | nadie | el mundo de afuera |
| Errores y hallazgos | `SldbSpec/Modulos/Hallazgos.lean` | nadie | la política del store |
| Grafo | `SldbSpec/Modulos/Grafo.lean` | Puertos (reloj, identidades) | nada |
| Árboles | `SldbSpec/Modulos/Arboles.lean` | nadie | nada |
| Consulta | `SldbSpec/Modulos/Consulta.lean` | Grafo | el lenguaje de consultas |
| Anclaje | `SldbSpec/Modulos/AnclajeModelo.lean` y `SldbSpec/Modulos/Anclaje.lean` | Puertos (disco: leer), Grafo, Árboles | las reglas de lectura, que son contenido declarado |
| Proyección | `SldbSpec/Modulos/Proyeccion.lean` | Puertos (disco: leer y escribir), Grafo, Árboles, Anclaje (la huella, anclar de nuevo) | las reglas de lectura y las proyecciones |
| Sostén | `SldbSpec/Modulos/Sosten.lean` | Grafo, Consulta, Anclaje | nada |
| Acción | `SldbSpec/Modulos/Accion.lean` | Grafo, Consulta, Sostén | el lenguaje de reglas |

Todos usan el vocabulario base de Errores y hallazgos. Eso no es dar por cumplido un contrato:
son tipos.

Los specs de cada módulo están en `docs/spec/modulos/`, con el mismo nombre.

Lo que falta para que esto esté bien dicho:

- **Lo que un módulo recibe "como parámetro" es un contrato de Puertos sin nombrar.** Abrir una
  fuente o escribirla son puertos. Hoy Anclaje y Proyección los reciben sueltos, sin exigir
  que cumplan el contrato de Puertos. Hay que atarlos.
- **Ningún contrato dice todavía qué exige de quien lo usa.** Están las promesas; faltan las
  condiciones de uso, salvo en Grafo (una operación que no cumple su condición no hace nada).

El contrato de Grafo es de refinamiento, y vale salvo renombrar. Una implementación dice cómo
se lee su estado como grafo del modelo. Cumple si, para cada operación, hay una identidad libre
y un instante libre tales que aplicarla en el modelo con esos dos da el mismo contenido que
aplicarla en el motor y mirar. No tiene que usar las identidades 0, 1, 2…, ni el reloj del
modelo, ni guardar listas en orden. Los demás siguen el mismo patrón contra su propio modelo.

Lo que se conserva por la equivalencia, y por eso hereda un motor: la estructura, la autoría,
que toda relación tiene quién la declaró, que no se quita un nodo ni un hecho firme, y que
una identidad no se reutiliza. Lo que no se conserva: lo que habla de contadores, del orden de
las listas y de repeticiones.

Cada contrato trae teoremas que muestran que una implementación tramposa concreta no cumple:
el puerto que no lee, la consulta que responde siempre "no hay nada", el Sostén que dice que
todo está firme, la proyección que tira el texto, el grafo que reutiliza una identidad.

Hallazgo de esta etapa, sin resolver:

- **Comparar corridas enteras.** El contrato de Grafo compara un paso. No está probado que la
  corrida entera de un motor desde el vacío sea equivalente, salvo renombrar, a la del modelo
  con sus contadores. Hace falta probar que el paso del modelo respeta la equivalencia. Faltan
  dos cosas en el spec: una ley en `Calculo` que diga que un cálculo no depende de los números
  de las identidades ni del orden de las listas, y que aceptar y descartar no nombren un hecho
  por su valor (decisión 19).
- **El contrato de Acción todavía compara con igualdad exacta** lo que se ve después de
  ejecutar una regla (`ModuloAccion.Cumple.con_regla`). Tiene que pasar a "el mismo
  contenido", como Grafo.

Sin integrar todavía entre módulos:

- El contrato de Árboles no da por cumplido el de Grafo: mientras el árbol leído sea un valor
  de afuera, no necesita nada de él. `docs/spec/mecanismos/modulos.md` dice que Árboles usa a
  Grafo. Depende de cómo queda adentro la estructura de un documento, que es decisión de JP.
- Nadie da por cumplidos los puertos de motor, de git y de sintaxis.

## Qué cambió con la primera revisión del concilio

Las tres revisiones están en `concilio/`. Coincidieron en defectos reales, y se corrigieron:

| Defecto | Corrección |
|---|---|
| El contrato de proyección se cumplía ignorando el texto | lo conservado tiene que recuperarse leyendo solo el texto que salió |
| `anclar` guardaba el lugar, no lo que se vio | el ancla y el hecho observado llevan el contenido y la huella |
| Una relación no tenía autor | `relacionar` deja un hecho declarado; es invariante que toda relación lo tiene |
| Retirar no bajaba la consecuencia | un nodo retirado cae como apoyo; una relación retirada no cuenta |
| "Ninguna operación" listaba operaciones a mano | conjunto cerrado `Op`, teoremas sobre `paso` |
| La autoría era una hipótesis | es una invariante que ningún paso rompe |
| El cruce dependía del orden | la junta de alcances es simétrica, y el cruce de ejes honestos es honesto |
| La fecha la ponía quien llamaba | el grafo tiene su reloj |
| El sensor aceptaba cualquier cosa | sin ancla no se siente; la misma huella no es un cambio |
| Varios teoremas eran triviales o hablaban de piezas sueltas | salieron (`Modelo` como lista, `Entrada`, `Direccion`) |

## Qué cambió con la segunda revisión

| Defecto | Corrección |
|---|---|
| Una operación que no cumplía su condición gastaba identidad y avanzaba el reloj | deja el grafo exactamente igual |
| Una regla podía dejar un hecho "observado" que nadie vio | una regla solo propone; no hay observación sin sensor, y es invariante |
| Lo calculado podía cambiar quién firmaba una regla | el creador sale de un hecho declarado |
| Todo hecho calculado quedaba con fecha cero | la fecha de lo calculado no se acota; lo firma un cálculo, y es invariante |
| Una proyección con pérdida tenía que poder editarse | se separó la de solo lectura de la editable |
| Faltaba que una identidad nombre un solo nodo | es parte de un grafo bien formado, y todo paso lo conserva |
| El cruce "no depende del orden" no estaba probado | probado para la clase de alcance; las causas salen en otro orden |
| Faltaba que ningún paso quite un ancla | probado |

## Qué cambió al integrar los contratos (paso 1)

| Defecto | Corrección |
|---|---|
| El modelo del grafo traía el ancla y las operaciones de Anclaje | Grafo guarda una carga sin leerla; el ancla, la vigente y anclar, notar un cambio y anclar de nuevo son de Anclaje, como secuencias de operaciones de Grafo |
| El modelo del grafo traía "una regla actúa" | es de Acción: leer el creador, comprobar que no está retirada, decir como propuesta |
| Sostén leía "movido" del modelo del grafo sin depender de Anclaje | "cambió afuera" lo define Anclaje, y Sostén lo usa |
| "Movido" quería decir dos cosas | queda solo para el estado de Sostén |
| Un cambio con la misma huella se veía al comprobar y no quedaba en el grafo | notar un cambio sigue a comprobar; la huella es solo un atajo |
| La fidelidad de Grafo imponía los contadores y el orden del modelo | vale salvo renombrar: identidad libre, instante libre, conjuntos |
| "El más nuevo" y "quien lo creó" se elegían por el lugar en la lista | se eligen por instante |
| Grafo solo "garantizaba" que toda observación tiene sensor | lo garantiza Anclaje, sobre las operaciones que el sistema expone; hay un teorema de que Grafo solo no |

## Qué cambió al integrar los contratos (paso 2)

| Defecto | Corrección |
|---|---|
| "Hay, no hay, no pude" tenía tres definiciones | una: `Lectura`, en el vocabulario base |
| "No se pudo mirar" tenía cinco, dos sin decir por qué | una: `Vista`, que no se construye sin un aviso |
| "Honesta" y "fiel" eran dos | una: `Respuesta.Honesta` |
| Cada módulo terminaba una operación a su manera | todas terminan con un `Reporte`: se hizo, no hacía falta, no se hizo con su aviso |
| Ningún módulo usaba Hallazgos, y Hallazgos dependía del grafo | Hallazgos trae el vocabulario base y no importa nada; todos lo usan |
| "No se hizo" exigía un error, y un choque al editar nunca puede ser error | "no se hizo" trae un hallazgo que dice por qué, de cualquier clase |
| Un módulo no podía poner la clase sin la política | arma avisos sin clase; clasifica quien expone (`ModuloHallazgos.exponer`) |
| Anclaje y Proyección entregaban una operación y nadie la aplicaba | aplican: reciben el estado y lo devuelven cambiado, con su reporte |
| `clasificar` podía esconder algo roto | la clase cuando un límite corrige a la política queda fijada por ley |

## Qué cambió al integrar los contratos (paso 3)

| Defecto | Corrección |
|---|---|
| La función de resumen no era de nadie | la huella es de Anclaje, cálculo puro |
| Leer un "dónde" llegaba como parámetro, y un Anclaje podía cumplir sin anclar nunca | es de Árboles, con la ley de ida y vuelta; toda parte que Árboles entrega se puede anclar |
| Abrir y escribir una fuente eran funciones sueltas | Anclaje y Proyección dan por cumplido el puerto de disco |
| Editar entregaba un texto y nadie lo escribía | Proyección escribe por el puerto; si el puerto no puede, el grafo no cambia |
| Después de editar, comprobar podía no contestar "igual" | editar verifica antes de escribir que la dirección sigue nombrando la parte |
| Grafo tenía su reloj y sus identidades; Puertos, los suyos | `ModuloGrafo.ConPuertos`: son los de los puertos, y con sus contratos se cumple el de Grafo |
| El reloj y las identidades cumplían sobre un mundo vacío | exigen un mundo inicial |
| Un Árboles con la raíz como hija de sí misma cumplía | ley sin ciclos |
| El principio 5 no tenía módulo | no es del kernel: lo garantiza la librería de modelos |

## Decisiones pendientes

Salieron al traducir y con el concilio. El modelo eligió algo para poder seguir, y lo dice en
el archivo. Son de JP.

1. **¿La duda es del nodo o del hecho?** estructuras.md pone "en qué se apoya" en el hecho. El
   modelo pone el apoyo como relación entre nodos.
2. **¿Qué estado tiene algo con un apoyo caído y otro firme?** Hoy queda en duda, que es más
   duro que el spec. Falta además cuándo dos apoyos son independientes.
3. **¿Anclar de nuevo un apoyo limpia a quienes dependían de él?** Hoy sí. El README dice que
   la duda "la ve quien revisa".
4. **¿Un cálculo puede observar?** Hoy sí: anotar acepta una observación firmada por un
   cálculo. No puede declarar, ni anclar.
5. **¿Una acción del sistema puede declarar?** Hoy no: calcula, observa o propone. El
   principio 4 dice que el sistema también corrige.
6. **¿Quién firma lo que calcula una regla?** Hoy, quien creó la regla.
7. **¿Retirar es definitivo?** Hoy sí.
8. **¿"Es la misma que" vale en los dos sentidos y se encadena?** Hoy no.
9. **¿Dos ediciones iguales sobre la misma parte chocan?** Hoy no.
10. **Modelo cerrado: ¿lo que sobra se informa o no entra?**
11. **¿Qué tan exacta es la proyección original?** Byte a byte, o con una normalización que
    la proyección declare.
12. **¿El núcleo conoce "retirado" y "cambió afuera"?** Grafo conoce "existe" y "retirado".
    "Cambió afuera" ya no es de Grafo: es una carga de Anclaje.
13. **La limpieza que quita nodos sin apoyo** ("aparte, posterior y pedida"): choca con que lo
    observado y lo declarado no se quitan. No está en el modelo.

14. **La huella, ¿es función del contenido y de la regla, o la trae el sensor?** Fijada así en
    esta etapa, la confirma JP: es función del contenido y de la regla, es de Anclaje, y es
    solo un atajo. Notar un cambio ya no decide por la huella: sigue a comprobar.
15. **Si lo de afuera vuelve a lo que se vio, ¿se anula el cambio?** Fijada así, la confirma
    JP: no. Solo anclar de nuevo deja firme.
16. **¿Qué hace de un nodo una regla?** Hoy cualquier nodo con creador puede "actuar".
17. **Descartar una propuesta no tiene autor ni deja rastro.** Y aceptar la conserva, así que
    se puede aceptar dos veces.
18. **¿Un cálculo puede leer lo que otro calculó?** Hoy no.
19. **Los hechos no tienen identidad:** aceptar y descartar los nombran por su valor. Es una
    de las dos cosas que impiden comparar corridas enteras salvo renombrar.
20. **¿Sobre algo retirado se puede seguir relacionando, anclando o notando cambios?** Hoy sí.
21. **¿Aceptar y retirar los puede hacer un agente, o solo una persona?** Hoy los dos.
22. **Una regla que no pasa al editar, ¿impide escribir o deja un hallazgo?** Hoy `pedir`
    impide.
23. **¿Cuál es la unidad de pérdida de una proyección?**
24. **Retirar el último apoyo saca de la duda.** Lo resuelven los estados firme, movido,
    suelto y sin apoyos, que están propuestos y no aprobados.
25. **La forma de la equivalencia salvo renombrar.** Conjuntos y no listas; la fecha de lo
    calculado no se compara; una carga no se renombra por dentro. Fijada así, la confirma JP.
27. **La clase cuando un límite corrige a la política.** Fijada así, la confirma JP: lo de
    afuera queda "esperado"; lo reparable que no se puede rehacer queda "error".
28. **"No se hizo" sin error.** Fijada así, la confirma JP: basta un hallazgo que diga por
    qué, de cualquier clase.
29. **Direcciones estables.** Fijada así, la confirma JP: es una propiedad que cada lenguaje
    declara, no una ley de Árboles. De ella depende E2E-2.
30. **El documento con partes.** Relaciones de estructura entre nodos, o la estructura dentro
    del nodo. Sin decidir. Es E2E-10.
26. **Los nombres.** "Cambió afuera" para lo que nota un ancla; "movido" solo para el estado
    de Sostén. Los nombres de los estados no están aprobados.

## Lo que no se pudo traducir

- **Reglas, modelos y acciones dentro de la red** (principio 4). Aquí la regla es un nodo,
  pero lo que hace lo pone una función de Lean. Hace falta un lenguaje de reglas interpretable
  dentro del grafo. Es la pieza más grande que falta.
- **Qué es un modelo**, y variación, herencia y composición (principio 5).
- **El modelo semántico del grafo** (ontología), con sus tres puntos sin decidir.
- **Grados y zonas de certeza**, y medir certeza y desorden (principio 7).
- **Reconocer una parte al volver a entrar.** La fusión supone que ya se sabe cuál parte es
  cuál.
- **Juntar y sintetizar.**
- **Stores**: un nombre vale en su store; relaciones entre stores.
- **Hooks.**

## Lo que esto no hace

Lean prueba cosas sobre el modelo, no sobre el código de kimun ni de sldb. Para que sirva de
test hace falta correr las mismas operaciones en el modelo y en el motor y comparar.
