# El spec de sldb en Lean

Estado: primera traducción, sin revisar por JP. Fecha: 2026-11-30. Lean 4.36, sin
dependencias.

Traduce por partes los niveles 1, 2 y 3 del spec (`docs/spec/principios/fundamentos.md`,
`docs/spec/principios/README.md`, `docs/spec/estructuras.md`). Cada archivo cita la frase del
spec que traduce.

## Cómo se corre

```sh
cd docs/spec/lean
lake build
```

Si compila, todas las demostraciones valen. No hay ningún `sorry`.

## Qué hay

Hay tres clases de cosas, y conviene no confundirlas:

- **Probado sobre el modelo de referencia.** `Operaciones.lean` define el grafo más simple que
  cumple el spec y sus operaciones. Los teoremas dicen qué cumple ese modelo. Una
  implementación (kimun, sldb) se compara contra él.
- **Garantizado por el tipo.** Cosas que no necesitan teorema porque no se pueden escribir mal:
  un hecho sin autor no se puede construir; una consulta no devuelve un grafo.
- **Contrato.** Donde no hay un modelo único (una proyección a texto), se fija qué tiene que
  cumplir cualquiera, y se muestra un caso que lo cumple.

| Archivo | Parte del spec | Qué fija | Teoremas |
|---|---|---|---|
| `SldbSpec/Basico.lean` | estructuras: nodo, relación, hecho, ancla | las piezas y qué es un grafo bien formado | 0 |
| `SldbSpec/Operaciones.lean` | nivel 2: entrar, retirar, rehacer | el modelo de referencia | 0 |
| `SldbSpec/P1_Relaciones.lean` | principio 1 | "es la misma que" solo se declara; un nombre vale en su store | 3 |
| `SldbSpec/P2_Proyeccion.lean` | principio 2 | contrato de toda proyección; la exacta; la original | 1 |
| `SldbSpec/P3_Identidad.lean` | principio 3 | la identidad no se reutiliza; el nodo permanece; anclar crea un nodo; no hay reconexión sola | 10 |
| `SldbSpec/P4_Accion.lean` | principio 4 | toda acción tiene autor; una acción no declara | 2 |
| `SldbSpec/P5_Tipos.lean` | principio 5 | nada exige un tipo; lo que sobra entra; los ejes no se mezclan | 5 |
| `SldbSpec/P6_Autoria.lean` | principio 6 | un cálculo no declara; aceptar una propuesta no la reescribe | 5 |
| `SldbSpec/P7_NadaSeBorra.lean` | principio 7 | lo observado y lo declarado no se quitan; lo calculado se rehace igual | 9 |
| `SldbSpec/P7_Sosten.lean` | principio 7 | un cambio baja por los apoyos y es local; reanclar deja firme | 5 |
| `SldbSpec/P8_Consulta.lean` | principio 8 | "no hay" no es "no se miró"; el cruce de ejes; no elegir en silencio | 4 |
| `SldbSpec/Nivel2_Edicion.lean` | nivel 2: editar | fusión sobre la versión vista; proponer, comprobar, escribir | 7 |

## Lo que quedó sin traducir

Cada archivo termina con una sección "Abierto". Resumen:

- **Grados de certeza.** Solo está "en duda o no". Qué pasa con algo que conserva otro apoyo,
  y con los ciclos de apoyos, espera decisión.
- **Qué tan exacta es la proyección original.** Byte a byte o salvo espacios.
- **Cuál es el valor actual** de una parte con varias observaciones.
- **Quién firma lo que calcula una regla**: quien la declaró o un cálculo.
- **Hooks**: disparador, condición y puertas.
- **Variación, herencia y composición** entre modelos.
- **El modelo semántico del grafo**, con sus tres puntos sin decidir.
- **Juntar y sintetizar**: quién dice que dos anclajes dicen lo mismo.
- **Anclar una parte que contiene otras**: si es un nodo o varios.
- **Reconocer una parte al volver a entrar**: la identidad no depende del contenido ni de la
  posición, y no se escribe nada en el archivo. Falta decir con qué se reconoce.

## Lo que esto no hace

Lean prueba cosas sobre el modelo, no sobre el código de kimun ni de sldb. Para que sirva de
test hace falta correr las mismas operaciones en el modelo y en el motor y comparar. Eso es la
etapa siguiente.
