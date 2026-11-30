# El spec de sldb en Lean

Estado: tercera versión, después de dos revisiones del concilio. Sin revisar por
JP. Fecha: 2026-11-30. Lean 4.36, sin dependencias.

Traduce por partes los niveles 1, 2 y 3 del spec (`docs/spec/principios/fundamentos.md`,
`docs/spec/principios/README.md`, `docs/spec/estructuras.md`). Cada archivo cita la frase del
spec que traduce.

## Cómo se corre

```sh
export PATH=$HOME/.elan/bin:$PATH
cd docs/spec/lean
lake build
```

Si compila, todas las demostraciones valen. No hay ningún `sorry`. Son 309 teoremas: 109 del spec general y 200 de los contratos de módulo.

## Cómo está armado

- **Un modelo de referencia.** `Basico.lean` define las piezas y `Operaciones.lean` el conjunto
  cerrado de operaciones (`Op`). Todo lo que le pasa al grafo es `Grafo.paso`. Por eso "ninguna
  operación hace tal cosa" es un teorema sobre todas, no sobre una lista escrita a mano.
- **Invariantes.** `Pasos.lean` prueba que todo paso conserva un grafo bien formado. Los
  archivos `P1` a `P8` prueban, cada uno, algo que ningún paso rompe.
- **Contratos.** Para la proyección a texto y la consulta no hay un modelo único. Ahí se fija
  qué tiene que cumplir cualquiera.

No es cómo se implementa sldb ni kimun. Es contra qué se compara una implementación.

| Archivo | Parte del spec | Qué fija | Teoremas |
|---|---|---|---|
| `SldbSpec/Basico.lean` | estructuras: nodo, relación, hecho, ancla | las piezas; qué es un grafo bien formado | 0 |
| `SldbSpec/Operaciones.lean` | nivel 2 | las operaciones, como conjunto cerrado | 0 |
| `SldbSpec/Pasos.lean` | (base) | todo paso conserva un grafo bien formado | 9 |
| `SldbSpec/P1_Relaciones.lean` | principio 1 | toda relación la declaró alguien; "es la misma que" solo se declara | 5 |
| `SldbSpec/P2_Proyeccion.lean` | principio 2 | contrato: lo conservado se recupera leyendo solo el texto; la exacta distingue grafos | 9 |
| `SldbSpec/P3_Identidad.lean` | principio 3 | ningún paso quita un nodo ni reutiliza una identidad; anclar crea un nodo; no hay reconexión sola; sin sensor no se siente | 19 |
| `SldbSpec/P4_Accion.lean` | principio 4 | la regla es un nodo; la acción la firma quien creó la regla; una regla retirada no actúa | 5 |
| `SldbSpec/P5_Tipos.lean` | principio 5 | se puede anclar sin tipos. Casi todo lo demás espera decisión | 2 |
| `SldbSpec/P6_Autoria.lean` | principio 6 | ningún paso deja una declaración de un cálculo; aceptar no reescribe la propuesta | 10 |
| `SldbSpec/P7_NadaSeBorra.lean` | principio 7 | ningún paso quita lo observado ni lo declarado; lo calculado se rehace igual | 13 |
| `SldbSpec/P7_Sosten.lean` | principio 7 | un cambio o un retiro bajan por los apoyos; un cambio es local; reanclar | 12 |
| `SldbSpec/P8_Consulta.lean` | principio 8 | consulta honesta; el cruce de ejes es honesto y no depende del orden | 6 |
| `SldbSpec/Nivel2_Edicion.lean` | nivel 2: editar | proponer, comprobar, escribir; fusión sobre la versión vista | 9 |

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

| Módulo | Contrato | Da por cumplido el contrato de | Recibe de afuera, como parámetro | Teoremas |
|---|---|---|---|---|
| Puertos | `SldbSpec/Modulos/Puertos.lean` | nadie | el mundo de afuera | 41 |
| Errores y hallazgos | `SldbSpec/Modulos/Hallazgos.lean` | nadie | la política del store | 22 |
| Grafo | `SldbSpec/Modulos/Grafo.lean` | nadie | nada | 8 |
| Árboles | `SldbSpec/Modulos/Arboles.lean` | nadie | nada | 15 |
| Consulta | `SldbSpec/Modulos/Consulta.lean` | Grafo | el lenguaje de consultas | 26 |
| Anclaje | `SldbSpec/Modulos/Anclaje.lean` | Árboles | abrir una fuente, la función de resumen, las reglas de lectura | 11 |
| Proyección | `SldbSpec/Modulos/Proyeccion.lean` | Árboles | lo mismo que Anclaje, y escribir una fuente | 14 |
| Sostén | `SldbSpec/Modulos/Sosten.lean` | Grafo, Consulta | nada | 56 |
| Acción | `SldbSpec/Modulos/Accion.lean` | Grafo, Consulta, Sostén | el lenguaje de reglas | 17 |

Los specs de cada módulo están en `docs/spec/modulos/`, con el mismo nombre.

Lo que falta para que esto esté bien dicho:

- **Lo que un módulo recibe "como parámetro" es un contrato de Puertos sin nombrar.** Abrir una
  fuente o escribirla son puertos. Hoy Anclaje y Proyección los reciben sueltos, sin exigir
  que cumplan el contrato de Puertos. Hay que atarlos.
- **Ningún contrato dice todavía qué exige de quien lo usa.** Están las promesas; faltan las
  condiciones de uso, salvo en Grafo (una operación que no cumple su condición no hace nada).

El contrato de Grafo es de refinamiento: una implementación dice cómo se lee su estado como
grafo del modelo, y cumple si aplicar una operación y mirar da lo mismo que mirar y aplicarla
en el modelo. Los demás siguen el mismo patrón contra su propio modelo.

Cada contrato trae teoremas que muestran que una implementación tramposa concreta no cumple:
el puerto que no lee, la consulta que responde siempre "no hay nada", el Sostén que dice que
todo está firme, la proyección que tira el texto.

Sin integrar todavía entre módulos:

- Puertos y Anclaje definen cada uno su tipo para "hay, no hay, no pude". Hay que dejar uno.
- El contrato de Árboles no da por cumplido el de Grafo: mientras el árbol leído sea un valor
  de afuera, no necesita nada de él. `docs/spec/mecanismos/modulos.md` dice que Árboles usa a
  Grafo. Depende de cómo queda adentro la estructura de un documento, que es decisión de JP.
- El contrato de Sostén no da por cumplido el de Anclaje, aunque `modulos.md` dice que depende
  de él: lo que necesita ya está en el modelo del grafo.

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

## Decisiones pendientes

Salieron al traducir y con el concilio. El modelo eligió algo para poder seguir, y lo dice en
el archivo. Son de JP.

1. **¿La duda es del nodo o del hecho?** estructuras.md pone "en qué se apoya" en el hecho. El
   modelo pone el apoyo como relación entre nodos.
2. **¿Qué estado tiene algo con un apoyo caído y otro firme?** Hoy queda en duda, que es más
   duro que el spec. Falta además cuándo dos apoyos son independientes.
3. **¿Anclar de nuevo un apoyo limpia a quienes dependían de él?** Hoy sí. El README dice que
   la duda "la ve quien revisa".
4. **¿Un cálculo puede observar?** Hoy sí (un sensor del sistema). No puede declarar.
5. **¿Una acción del sistema puede declarar?** Hoy no: calcula, observa o propone. El
   principio 4 dice que el sistema también corrige.
6. **¿Quién firma lo que calcula una regla?** Hoy, quien creó la regla.
7. **¿Retirar es definitivo?** Hoy sí.
8. **¿"Es la misma que" vale en los dos sentidos y se encadena?** Hoy no.
9. **¿Dos ediciones iguales sobre la misma parte chocan?** Hoy no.
10. **Modelo cerrado: ¿lo que sobra se informa o no entra?**
11. **¿Qué tan exacta es la proyección original?** Byte a byte, o con una normalización que
    la proyección declare.
12. **¿El núcleo conoce "retirado" y "cambió afuera"?** Hoy sí: si fueran texto libre no
    podría verlos.
13. **La limpieza que quita nodos sin apoyo** ("aparte, posterior y pedida"): choca con que lo
    observado y lo declarado no se quitan. No está en el modelo.

14. **La huella, ¿es función del contenido y de la regla, o la trae el sensor?** Hoy la trae
    quien llama. El módulo Anclaje la fija como función.
15. **Si lo de afuera vuelve a lo que se vio, ¿se anula el cambio?** Hoy no: solo anclar de
    nuevo deja firme.
16. **¿Qué hace de un nodo una regla?** Hoy cualquier nodo con creador puede "actuar".
17. **Descartar una propuesta no tiene autor ni deja rastro.** Y aceptar la conserva, así que
    se puede aceptar dos veces.
18. **¿Un cálculo puede leer lo que otro calculó?** Hoy no.
19. **Los hechos no tienen identidad:** aceptar y descartar los nombran por su valor.
20. **¿Sobre algo retirado se puede seguir relacionando, anclando o notando cambios?** Hoy sí.
21. **¿Aceptar y retirar los puede hacer un agente, o solo una persona?** Hoy los dos.
22. **Una regla que no pasa al editar, ¿impide escribir o deja un hallazgo?** Hoy `pedir`
    impide.
23. **¿Cuál es la unidad de pérdida de una proyección?**
24. **Retirar el último apoyo saca de la duda.** Lo resuelven los estados firme, movido,
    suelto y sin apoyos, que están propuestos y no aprobados.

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
