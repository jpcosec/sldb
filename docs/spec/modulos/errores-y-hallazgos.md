# Módulo Errores y hallazgos

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Su contrato en Lean está en `docs/spec/lean/SldbSpec/Modulos/Hallazgos.lean`.

## Qué hace

Es el lenguaje común con que cualquier módulo dice que algo no se hizo o que algo no calza.

Fija cuatro cosas:

1. Todo hallazgo tiene una clase: esperado, reparable o error.
2. Lo esperable nunca frena. Un error dice cómo se repara.
3. Una operación que no se hizo lo dice, y no queda a medias.
4. Una lectura que no miró todo lo dice, y dice por qué.

Las tres primeras salen de la regla de JP del 2026-11-28
(`docs/spec/mecanismos/estado-y-git.md`). La cuarta, del principio 8.

## Qué no hace

- No trae ninguna lista de estados. Qué estado es de qué clase lo dice la política de cada
  store. El módulo la recibe como dato.
- No repara. Fija cómo se atiende un reparable; el arreglo lo entrega quien encontró el
  problema.
- No guarda nada y no habla con afuera.
- No conoce el grafo. Un hallazgo es un valor que se entrega, no un hecho del grafo.
- No decide el código de salida ni cómo se muestra un hallazgo. Eso es de cada cara.

## De quién depende

De nadie. Usa dos definiciones del principio 8 que ya están en el spec general: el alcance de
una respuesta y la respuesta.

## Qué entrega

### El hallazgo

Un hallazgo dice:

- **código**: un nombre estable;
- **sujeto**: de qué se habla;
- **qué pasó**;
- **clase**: esperado, reparable o error;
- **origen**: de dónde sale;
- **lo no mirado**: qué quedó sin mirar por esto, si algo quedó.

Las clases (en `estado-y-git.md` la primera se llama "hecho"; aquí no, para no confundirla con
el hecho del grafo):

| Clase | Qué pasa | Qué obliga a decir |
|---|---|---|
| esperado | se informa y no detiene nada | si sale de un arreglo, qué se arregló |
| reparable | se arregla solo la primera vez que se ve | cómo se repara a mano si el arreglo falla |
| error | detiene la operación que lo encontró, y solo esa | cómo se repara |

No se puede armar un error sin decir cómo se repara. El texto no puede estar vacío.

El origen tiene tres casos:

| Origen | Qué es |
|---|---|
| estado de afuera | cómo están las cosas afuera: un puerto contestó "hay esto" o "no hay" |
| falla | un puerto contestó "no pude" |
| adentro | algo del grafo o del store no calza |

"Lo no mirado" va aparte de la clase. Un store enlazado que no está es esperado, y aun así
deja algo sin mirar.

### Las operaciones

| Operación | Entrada | Salida |
|---|---|---|
| clasificar | la política del store; lo encontrado (estado, origen, si se puede rehacer, código, sujeto, qué pasó, lo no mirado) | un hallazgo con su clase |
| juntar | los informes de varias operaciones | el resultado de cada una, en orden, y todos los hallazgos |
| frena | unos hallazgos | sí o no |
| atender | lo que no es caché; un arreglo; un hallazgo reparable; el estado | el estado, arreglado o igual, y el hallazgo como esperado o como error |

Un **arreglo** tiene tres partes: cómo se comprueba si el problema está, cómo se intenta
arreglar, y qué dice haber hecho.

### El informe de una operación

Una operación termina de una de tres formas:

| Resultado | Qué quiere decir |
|---|---|
| se hizo | cambió lo que tenía que cambiar |
| no hacía falta | no había nada que hacer; no es un error |
| no se hizo | no cumplió su condición, o encontró un error |

Y entrega su resultado junto con sus hallazgos.

### El informe de una lectura

Una respuesta, con su alcance (todo, una parte, nada), más sus hallazgos.

## Qué garantiza

Demostrado a partir del contrato:

- Hallazgos sin ningún error no frenan. Esperados y reparables nunca impiden un merge ni un
  test.
- Lo que viene de cómo están las cosas afuera no frena con ninguna política. Tampoco con una
  que diga que todo es error.
- Un error frena aunque esté rodeado de esperados.
- Frenar no depende del orden ni de cómo se agrupen los hallazgos.
- Varias operaciones juntas frenan si y solo si alguna no se hizo.
- Una operación que se hizo sigue hecha después de juntarla con una que falló.
- Si una operación encuentra un error, no cambia nada. Si cambió algo, se hizo y no trae
  ningún error.
- Atender nunca cambia lo que no es caché, sea cual sea el arreglo que le pasen.
- Se arregla una vez: si atender no termina en error, la misma comprobación ya no encuentra
  el problema.
- Atender un reparable nunca lo deja como reparable: o queda arreglado y dicho, o es un error
  que dice cómo se repara a mano.
- Juntar dos lecturas bien informadas da una lectura bien informada.
- Una lectura sin ningún hallazgo que deje algo sin mirar no dice que faltó algo.

## El contrato

**Clasificar.**

- No cambia de qué se habla: código, sujeto, qué pasó, origen y lo no mirado pasan igual.
- El piso: lo que tiene origen "estado de afuera" nunca es error, diga lo que diga la política.
- Solo es reparable lo que se puede rehacer.
- Fuera de esos dos límites, vale lo que dice la política, con su texto.

**Juntar.** No cambia el resultado de ninguna operación. No pierde ni inventa hallazgos.

**Frena.** Sí, si y solo si hay al menos un error.

**Atender.**

- Si el arreglo sirve, queda hecho, y el hallazgo pasa a esperado y dice qué se arregló. Sirve
  cuando dio un estado nuevo, ahí el problema ya no está, y lo que no es caché quedó igual.
- Si no sirve, no cambia nada y el hallazgo pasa a error, con cómo se repara a mano.
- Lo que no es reparable queda igual.
- No cambia de qué se habla.

**Un informe de operación bien hecho.** Dice "no se hizo" si y solo si trae al menos un error.
No hay un "no se hizo" callado.

**Una operación honesta.** Informa bien, y si no se hizo deja todo como estaba.

**Un informe de lectura bien hecho.**

- Todo lo que el alcance dice que faltó tiene un hallazgo que lo explica.
- Si un hallazgo dejó algo sin mirar, la respuesta no puede decir que miró todo.

Qué implementación tramposa descarta cada ley:

| Ley | Qué descarta |
|---|---|
| clasificar no cambia de qué se habla | la que devuelve siempre el mismo hallazgo |
| el piso | la que obedece a una política que llama error a un archivo modificado |
| solo es reparable lo que se puede rehacer | la que deja arreglar solo algo declarado u observado |
| vale lo que dice la política | la que no mira la política y dice que todo es esperado, para no frenar nunca; la que cambia el texto de cómo se repara |
| juntar no cambia resultados | la que marca todo como fallido porque una operación falló |
| juntar no pierde ni inventa | la que se queda con los hallazgos del primer informe y tapa los demás |
| frena si y solo si hay un error | la que nunca frena; la que frena por un esperado |
| si el arreglo sirve, queda hecho y dicho | la que dice que arregló y no hace nada; la que arregla y no lo dice |
| si no sirve, no cambia nada y es error | la que deja el estado a medio arreglar; la que acepta un arreglo que tocó algo que no es caché; la que calla que falló |
| lo que no es reparable queda igual | la que "arregla" un error o un esperado |
| informe bien hecho | la operación que no se hizo y no dice por qué |
| operación honesta | la que cambia algo y dice que no se hizo |
| lectura bien hecha | la que dice que miró todo cuando un store enlazado no estaba; la que dice "faltó tal cosa" sin motivo |

Lo que estas leyes no ven: una operación que dice "se hizo" y no hizo lo que debía. Eso lo
fija el contrato de cada módulo (en Grafo, que aplicar y mirar da lo mismo que el modelo).

## Abierto

Decisiones pendientes, marcadas en el Lean:

- **El origen y el piso.** Propuesta del coordinador (2026-11-30), sin aprobar. Sale de la
  frase de JP: "que haya un archivo modificado o no trackeado NUNCA debería impedir un merge o
  un test", y del principio 3: afuera las cosas se mueven y desaparecen sin pedir permiso, y
  eso es normal. Fija el piso sin poner nombres de estados en el núcleo.
- **Qué clase queda cuando un límite corrige a la política.** El contrato solo dice qué no
  puede ser. La instancia de referencia deja "esperado" lo que viene de afuera, y "error" lo
  que la política llamó reparable y no se puede rehacer.

Lo que el spec no dice y aquí no se fijó:

- **Dónde se registran los hallazgos.** `estado-y-git.md` dice que un estado esperado "se
  registra". No dice dónde, ni con qué autor (principio 6). Si se registran en el grafo, lo
  hace quien use este módulo.
- **Quién dice que algo se puede rehacer.** Hoy lo dice quien lo encontró. Podría salir del
  grafo: lo calculado se puede rehacer, lo declarado y lo observado no.
- **Si el texto de cómo se repara sirve.** El contrato garantiza que no está vacío. Que sirva
  no se puede probar.
- **Qué pasa si el problema ya no está al atender.** El contrato no lo distingue.
- **Los "porque" de un alcance "nada".** Aquí se tratan igual que lo que faltó en un alcance
  "parte": cada uno necesita un hallazgo que lo explique.
- **Un error dentro de una lectura.** Un documento que no se puede leer deja algo sin mirar.
  No se fijó que todo error de lectura tenga que decir qué dejó sin mirar.
- **Usos obsoletos** (el "warning" del código de hoy). No están en el spec y no se
  incluyeron.
- **La política misma**: dónde se declara y con qué forma. Es de la administración del store.
