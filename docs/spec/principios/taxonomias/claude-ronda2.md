# Ronda 2 del concilio: correspondencia, 5W1H+ y whitepaper (versión de Claude)

2026-11-27. Entrada: las tres taxonomías (`codex.md`, `agy.md`, `claude.md`), `../metodologia.md`
(incluido el «Criterio 5W1H+») y las fichas. Todo sigue siendo candidato hasta que JP lo apruebe.

Una corrección a mi versión 1 antes de empezar: no tiene «más de 100» principios. Tiene 78
principios de sldb (clases A a O) y 8 reglas de trabajo (Z). Y corrijo un estado: B.2.1 («lo
reconstruible se borra sin perder nada») no se cumple del todo. Los padres y las equivalencias de
tags declarados a mano viven solo en la caché y se pierden al borrarla (CAP-046). Codex y agy lo
vieron y yo no.

## 1. Cómo leí las otras dos

- **codex** (22 principios en 3 ramas) es el más austero. Sube al cuerpo solo lo que pasa las cuatro
  pruebas y baja a «mecanismo» o «decisión de arquitectura» casi todo lo que en mi versión es
  persistencia, Merkle, atomicidad, anillos y automatización. También deja fuera, como candidatos de
  agente, varios de mis principios de transparencia (leer no escribe, contradicción marcada,
  trazabilidad).
- **agy** (59 principios en 6 clases) queda entre las dos. Tiene casi todos mis principios, en
  general más fundidos. Además sube al cuerpo algunos que yo dejé fuera: la homoiconicidad, la
  especialización de clases, la trazabilidad de toda respuesta y las unidades que absorben su propia
  variedad.

El criterio 5W1H+ resuelve la mayor parte de la diferencia de tamaño. Lo que codex llama
«mecanismo» y yo dejé como principio suele ser un **cómo** o un **dónde**: no va en la página de
principios, va al spec, colgado de un qué o un porqué.

## 2. Tabla de correspondencia y pregunta 5W1H+ de cada principio mío

Columnas: mi principio · el de codex · el de agy · la pregunta que contesta · adónde va. «WP n»
remite al whitepaper de la sección 5; «spec ← n» quiere decir que va al spec, colgado de la
proposición n; «3.er nivel ← n» quiere decir que es un comentario de tercer nivel, fuera del límite
de 30.

| Mío | codex | agy | 5W1H+ | Destino |
|---|---|---|---|---|
| A.1.1 objeto: estructura derivable, no Markdown | 1.1 e intro | 1.1.1 | what | WP 1.1 |
| A.1.2 función: sensorizar, no almacenar | 3.3 (en parte) | 2.2.1 (en parte) | why | WP 1, 1.2 |
| A.1.3 no le exige nada a la fuente | 1.2 (K-119) | 2.1.1 (en parte) | how_not | WP 1.3 |
| A.1.4 el grafo es parte de sldb | 2.5 | — (lo deja en su contradicción 10) | what | 3.er nivel ← 1.1 |
| A.2.1 no es editor, ni BD con export, ni generador de docs | — (excluye P-009) | — | how_not débil | fuera (ver §4.6) |
| B.1.1 la realidad está en las fuentes | 3.1 | 2.1.1 | why | WP 2, 2.1 |
| B.1.2 la fuente cambia sin pasar por sldb | 4.2 | 3.1.4 | what | WP 2.1 |
| B.2.1 lo reconstruible no manda | 3.2 | 2.1.3 | what | WP 2.2 |
| B.2.2 manda la declaración, no el índice | 3.2 | 2.1.2 | what | WP 2.2 |
| B.2.3 canónico no es guardado | 3.2 (K-084) | 2.1.3 (K-084) | why | 3.er nivel ← 2.2 |
| B.2.4 aristas estructurales derivadas | 3.2 (C-150) | 5.1.4 | how | spec ← 2.2 |
| B.3.1 procedencia: quién, autoridad, vía | 3.1 | 2.1.2, 5.2.4 | what | WP 2.3 |
| B.3.2 determinista, motor, afirmación | 3.1 (K-044) | 2.1.2 | what | WP 2.3 |
| B.4.1 registrar no es establecer | fuera (candidato de agente) | 3.3.1, 3.3.2 | how_not | WP 2.3 |
| B.4.2 qué prueba una huella | 4.1 | 3.1.2 | what | WP 5.1 |
| C.1.1 significan por sus relaciones | 2.3 | 1.2.1 | why | WP 3, 3.1 |
| C.1.2 solo nodos y relaciones tipadas | 1.3 | 1.2.1, 1.2.3 | what | WP 3.2 |
| C.1.3 el enlace del texto es una relación | 1.3 | 1.2.3 | what | WP 3.2 |
| C.1.4 las propiedades son relaciones | 1.3 | 1.2.3 | what | WP 3.2 |
| C.1.5 nodos dentro de nodos | 1.3 | 1.2.3 | what | WP 3.2 |
| C.1.6 una arista termina en cualquier dirección | 2.2 | 5.1.3 | where | spec ← 3.2 |
| C.1.7 propiedades de una relación por contexto | 2.3 (K-067) | 1.3.1 | what | WP 3.3 |
| C.2.1 nombres por contexto; el store es el primero | 2.3 | 1.3.1 | what | WP 3.3 |
| C.2.2 cruzar contextos es curaduría | 2.3 | 1.3.2, 1.3.3 | how_not | WP 3.3 |
| C.2.3 lo mismo en dos fuentes son dos cosas | — (K-038 en 2.3, sin decidir) | — (su contradicción 13) | how_not | fuera: en disputa |
| D.1.1 todo entra como árbol, Markdown y código igual | 1.1 | 1.1.2, 1.2.2 | what | WP 4, 4.1 |
| D.1.2 sldb escribe código | 1.4 | 1.1.2 | what | WP 4.1 |
| D.1.3 no todo se sigue | 3.3 | 2.2.1 | why | WP 1.3 |
| D.1.4 no se pierde lo que el autor escribió | 1.4 (en parte) | 3.3.3 (A-025) | how_not | WP 6.2 |
| D.1.5 significado y forma separados | 1.4 (P-055) | 1.1.4 | how | spec ← 4.1 |
| D.2.1 un documento no necesita modelo | 1.2 | 1.1.2 (C-125) | what | WP 4.2 |
| D.2.2 el modelo es consecuencia | 1.2 | — (su contradicción 2) | what | WP 4.2 |
| D.2.3 los objetos actuales se absorben | anexo, C-143 en 1.3 | 1.2.5 | how | spec ← 4.2 |
| D.2.4 una clase cambiada es otra clase | — (su contradicción «modelo y clase») | 4.3.2 | what | 3.er nivel ← 4.2 |
| D.2.5 un modelo se define en su store dueño | — (su contradicción) | 6.3.2 | where | spec ← 4.2 |
| D.2.6 varias clases por nodo, una por eje | 1.2 (K-115) | 1.2.4 | what | WP 4.2 |
| E.1.1 la identidad no es hash ni lugar | — (su contradicción de continuidad) | 3.1.2 (en parte) | how_not | WP 5.1 |
| E.1.2 id, contenido, hash y embedding separados | 4.1 (K-099) | 3.1.2 | what | WP 5.1 |
| E.2.1 direcciones bajo el store, no en disco | 2.1 | 5.1.2 | what | WP 5.2 |
| E.2.2 dos espacios y una gramática | 2.1 | 5.1.2 | how | spec ← 5.2 |
| E.2.3 todo se alcanza por dirección | 2.2 | 5.1.2 | what | WP 5.2 |
| E.2.4 nunca por posición | 2.2 (J-057) | 3.1.5 | how_not | WP 5.2 |
| E.3.1 anclar es fundamentar | 2.4 | 3.1.1 | what | WP 5.3 |
| E.3.2 ancla a un resultado ejecutado | 2.4 | — (su contradicción 9) | what | WP 5.3 |
| E.3.3 por nombre, no por línea | — | 3.1.5 | how | spec ← 5.3 |
| E.3.4 el estado del ancla se calcula al leer | 3.2 (C-207) | 4.2.3 | how | spec ← 2.2 |
| F.1 los hashes detectan sin guardar | 3.3, 4.1 | 2.2.1 | why | WP 1.2 |
| F.2 árbol de Merkle | 4.2 (lo baja a mecanismo) | 5.3.1 | how | spec ← 1.2 |
| F.3 una sola lógica de cambio | 4.2 | 3.1.4 | what | WP 6.1 |
| F.4 clasificar el cambio | 4.1 | 3.1.3 | how | spec ← 6.1 |
| F.5 alerta frente a error | 4.5 | 3.2.2 | what | WP 6.4 |
| F.6 huella sobre la forma canónica | 4.1 | 2.2.3, 3.1.3 | how | spec ← 1.2 |
| G.1 nunca perder datos | 4.3 | 5.2.1 | why | WP 6, 6.2 |
| G.2 borrar marca a los dependientes | 4.3 | 5.2.2 | how_not | WP 6.2 |
| G.3 todo o nada | fuera (mecanismo de 4.3) | 5.2.3 | how | spec ← 6.2 |
| G.4 la operación completa | 5.3 | 5.2.4 | what | WP 6.3 |
| G.5 un conflicto no pisa | 4.3 (P-030) | 5.2.3 | how_not | spec ← 6.2 |
| G.6 leer no escribe | fuera (candidato) | 2.2.2 | how_not | spec ← 6.3 |
| H.1 la pérdida de soporte no se oculta | 4.3, 2.4 (en parte) | 3.2.1 | why | WP 6.4 |
| H.2 la alerta nunca es silenciosa | 4.5 | 3.2.2 | how_not | WP 6.4 |
| H.3 la falta de dato no es dato | 4.1 (A-001, C-039) | 3.2.3 | how_not | WP 6.4 |
| H.4 la ambigüedad es error | 2.2 (A-012); A-018 fuera | 3.2.3 | how_not | WP 6.4 |
| H.5 una contradicción se marca | fuera (candidato) | 3.2.4 | what | 3.er nivel ← 6.4 |
| H.6 lo que falta se informa | 5.3 (A-006); excluye A-007 y A-023 | 3.2.3, 6.3.1 | how_not | WP 6.4 |
| I.1 dónde vive cada invariante | 4.4 | 4.2.1 | where | spec ← 6.3 |
| I.2 los consumidores escriben las reglas | 4.4, 5.1 | 4.1.1 | what | WP 7.1 |
| I.3 mundo cerrado | fuera (P-070: elección de lenguaje) | 4.2.2 | how | spec ← 6.3 |
| J.1 todo lo modelado es dato | 5.4 | 4.1.1 | what | WP 7.2 |
| J.2 vistas declaradas, sin proveedores en Python | 5.4 (A-017) | 4.1.1 | how_not | WP 7.2 |
| J.3 un estándar es una notación | 5.1 (C-104) | 4.1.3 | how_not | WP 7.2 |
| J.4 nada suelto; máquinas de estado | 5.4 | 6.1.3, 4.1.1 | what | WP 7.2 |
| J.5 no escribir a mano lo derivable | 3.1 (K-123), 5.5 | 4.3.3 | how_not | 3.er nivel ← 7.2 |
| K.1 lo genérico va en sldb | 5.1 | 6.1.1 | what | WP 7, 7.1 |
| K.2 se agrega en sldb; incorporar hacia adentro | 5.1 (C-053, J-062) | 6.1.3 | how | spec ← 7.1 |
| K.3 el producto no nombra su repo | 5.1, 5.5 | 6.1.2 | for_whom | WP 7.1 |
| K.4 interfaces como editores | fuera (C-052, C-111) | 6.2.3 (en parte) | where | spec ← 7.3 |
| L.1 una sola puerta | 5.3 | 6.2.2 | what | WP 7.3 |
| L.2 las caras no agregan operaciones | 5.3 | 6.2.3 | how_not | WP 7.3 |
| L.3 operaciones ortogonales | 2.6 | 5.1.1 | how | spec ← 7.3 |
| L.4 anillos | 5.2 | 6.2.1, 6.2.5 | where | spec ← 7.3 |
| M.1 puerta de persistencia, backend abierto | fuera (arquitectura) | 6.2.4 | how | spec ← 7.3 |
| M.2 guarda lo propio; documentos enteros como segunda función | 3.3 | — (su contradicción 8) | what | 3.er nivel ← 1.2, en disputa |
| M.3 el motor es dueño del grafo | fuera (arquitectura) | 6.2.4; su contradicción 10 | where | spec ← 7.3 |
| M.4 el pasado se le pregunta a git | — (su contradicción de historia) | — (su contradicción 12) | where | spec ← 6.2, en disputa |
| N.1 automatización por etapas | fuera (calendario) | 5.3.2 | when | spec ← 6.1 |
| O.1 la lógica del núcleo es la de kimun | dirección del anexo, no proposición | 1.1.3 | why | WP 8 |
| Z.1 a Z.8 reglas de trabajo | fuera | fuera | how (del trabajo, no de sldb) | fuera |

## 3. Lo que tiene una sola versión

**Solo codex**
- 2.5: sldb contesta tanto qué dice un documento como qué se desprende del corpus (C-091, C-096).
  Yo dejé C-091 fuera y C-096 como no-meta.
- 5.5: la autoaplicación pone a prueba lo que se ofrece como genérico. Yo tengo pedazos en K.3 (C-007)
  y Z.5 (P-039), sin enunciarlo.

**Solo agy**
- 4.1.2: homoiconicidad; las declaraciones son datos en el mismo lenguaje de lo que operan.
- 4.3.1: lo que no calza se resuelve por especialización.
- 4.2.2: un solo lenguaje de predicados en todo el sistema. Yo tengo P-083 como pregunta abierta.
- 3.3.1, en parte: toda respuesta se puede trazar hasta su justificación.
- 6.2.1, en parte: unidades que absorben su propia variedad.
- 5.1.4, en parte: los análisis de grafo excluyen las relaciones derivadas por defecto.

**Solo yo**
- A.2.1 (no-metas), C.2.3 (dos fuentes son dos cosas).
- B.4.1, G.6, H.5: agy los tiene; codex los deja como candidatos.
- M.1 a M.4 y N.1: agy los tiene en parte; codex los saca como arquitectura o calendario.
- La clase Z entera.

## 4. Donde dos versiones dicen cosas incompatibles

1. **Ancla a un resultado ejecutado.** codex y yo la ponemos como principio (codex 2.4, mi E.3.2, por
   J-067). agy la enfrenta a «todo hecho que sldb no deriva entra como documento» (A-017, C-189) en
   su contradicción 9. Yo leo A-017 como regla de vistas y no veo choque, pero es una lectura.
2. **¿Hay documentos sin clase?** agy 4.3.1 («lo que no calza se especializa», sobre K-025 y K-085,
   «no hay documentos sin clase») choca con codex 1.2 y mi D.2.1 («un documento no necesita
   modelo», C-125).
3. **¿Se persiste lo derivado?** agy 4.2.3 dice que ningún hecho derivado se persiste nunca (P-068).
   Mi M.4 se apoya en C-079: el índice derivado se versiona porque su historia es la del árbol. codex
   señala la misma tensión.
4. **Homoiconicidad.** agy 4.1.2 la sube como principio (J-049, K-117, K-131). codex la saca porque el
   principio debe sobrevivir sin Clojure (K-151, prueba 2), y yo porque J-053 la saca de este
   refactor.
5. **Trazabilidad de toda respuesta.** agy 3.3.1 la da por cumplida hoy. codex la deja como candidato
   de agente (K-019, K-071), y yo la dejé fuera como capa G de kimun.
6. **P-009.** Yo la uso como no-meta («no es generador de documentación»). codex la excluye porque su
   frase «no hay fuente y salida» niega la autoridad por origen. Leemos la misma ficha al revés.
7. **Estados distintos para el mismo principio.**
   - B.2.1: lo corregí arriba.
   - H.1: agy pone «se cumple»; yo, «en parte», porque la reconexión es automática.
   - D.2.4: agy pone «tiene que ser»; yo, «en parte», porque `contract_mutation` existe.
8. **¿Principio o mecanismo?** Merkle, atomicidad, mundo cerrado, anillos, persistencia y motor.
   codex los baja a mecanismo; agy y yo los teníamos como principios. Con 5W1H+ deja de ser
   incompatible: son **how** o **where** y van al spec. Así quedan en la tabla.

## 5. Whitepaper (propuesta)

Proposiciones numeradas; cada decimal comenta a la anterior. Son 8 de primer nivel y 21 de segundo:
29 en total. Cada una lleva su origen, sus fichas y un caso real que decide, es decir, algo que
permite rechazar. Las cuatro pruebas están aplicadas: lo que no sobrevive sin la implementación
actual bajó al spec (§6), y lo que solo sostienen un agente o un contrato sin JP está marcado
**candidato**. «Hoy» dice si el código lo cumple.

**1. sldb sigue partes de fuentes estructuradas y avisa cuando cambian.**
- Origen: JP textual (J-070, J-072, J-080); contrato (identity.toml).
- Fichas: A.1.1, A.1.2.

**1.1** Una fuente es cualquier cosa con estructura que se puede derivar de forma determinista:
Markdown, código, una interfaz de programa. sldb no es «un grafo de documentos Markdown».
- Origen: JP textual (J-072); contrato (C-001, C-002).
- Fichas: C-001, C-002, P-001 a P-004, K-007, J-072. Comentario: el grafo es parte de sldb, no otro
  producto (K-138, C-089).
- Decide: rechaza escribir el «qué es» de las 17 páginas de objeto en términos de documentos
  Markdown. También rechaza que el código cuente como «representado» por convertirse en fichas
  Markdown (CAP-061).
- Hoy: en parte.

**1.2** sldb guarda lo que sigue de una fuente (qué marcó, sus hashes, sus anclas y relaciones), no
una copia, y detecta los cambios comparando hashes.
- Origen: JP textual (J-070: «por eso es que usamos hashes y no comparación bit a bit»).
- Fichas: J-070, J-080, C-127, P-014, K-031, K-079, K-081, K-049.
- Decide: rechaza guardar una copia verbatim «por si acaso» para poder detectar cambios.
- Hoy: en parte (el store guarda shards con valores de campo). Guardar documentos enteros como
  segunda función (J-071) está en tensión con esto: ver la pregunta 6.

**1.3** Seguir es elegir: no todo se sigue, lo que no se eligió queda en el archivo, y sldb no le
exige nada a la fuente para seguirla.
- Origen: JP textual (J-070: «no todo documento tiene por qué ser trackeado por completo»; K-119:
  «kimun solo ve, sintetiza y genera, y no debería exigir nada al resto»).
- Fichas: J-070, K-087, K-091, K-119, K-123, K-128, C-149.
- Decide: rechaza que vigilar una función obligue a seguir el archivo entero, y que seguir un archivo
  obligue a agregarle frontmatter o una plantilla.
- Hoy: tiene que ser. Si una sección no declarada es error o no, está abierto: pregunta 4.

**2. La realidad está en las fuentes; lo que sldb deriva no manda.**
- Origen: JP textual (K-130: «la regla más importante de este repo»; K-139).
- Fichas: B.1.1.

**2.1** Una fuente puede cambiar sin pasar por sldb, y eso no es corrupción sino un cambio que hay que
ver.
- Origen: paráfrasis (C-126, JP 2026-11-26/27); JP textual (K-130).
- Fichas: C-126, C-065, K-130, K-139.
- Decide: rechaza tratar una edición hecha a mano como daño del store. El README dice «no se edita a
  mano» (C-062), pero es una fuente de menos autoridad: se lista como conflicto, no se pregunta.
- Hoy: en parte (se detecta, pero no se revisa por un solo camino).

**2.2** Lo reconstruible (índices, cachés, resultados de reglas, estado de anclas) se borra y se
regenera sin perder nada y nunca tiene autoridad; entre una declaración y su índice manda la
declaración.
- Origen: paráfrasis (dueño en kimun, K-080; núcleo 6.3 citado en la decisión del kernel, C-146);
  contrato (C-080, C-182).
- Fichas: K-032, K-043, K-080, C-080, C-146, C-182, C-191, P-068.
- Decide: rechaza que los padres y equivalencias de tags declarados a mano vivan solo en la caché
  (CAP-046): tienen que estar en el store versionado (C-151).
- Hoy: en parte.

**2.3** Cada cosa responde según su origen: lo escrito lleva quién, con qué autoridad y por qué vía, y
registrar una afirmación (de una persona o de un modelo) no la vuelve verdadera.
- Origen: paráfrasis (provenance, dueño 2026-10-20; D7 del dueño en P-067).
- Fichas: C-171 a C-173, C-175, K-029, K-030, K-044, K-083, P-067, K-022, K-093.
- Decide: rechaza que un emparejamiento por similitud (CAP-055) o la salida de un LLM escriban una
  relación al store sin que alguien la declare. Y lo que no lleva firma vale lo mínimo (C-172).
- Hoy: se cumple.

**3. Todo es nodo y relación, y el sentido depende del contexto.**
- Origen: JP textual (K-118: «lo importante no es el nodo mismo, son sus relaciones»).
- Fichas: C.1.1.

**3.1** Un nodo vale por sus relaciones; puede existir sin ancla.
- Origen: JP textual (K-118).
- Fichas: K-003, K-054, K-118, K-116.
- Decide: rechaza exigir un ancla a toda ficha o nodo de significado.
- Hoy: en parte.

**3.2** El núcleo tiene solo nodos y relaciones tipadas: las propiedades, el contenido anidado y los
enlaces del texto también son relaciones.
- Origen: JP textual (J-052: «a los nodos se le pueden meter cosas adentro. esas cosas pueden tener
  relaciones también»); paráfrasis (C-135, C-136, C-140, C-141).
- Fichas: C-135, C-136, C-140 a C-142, J-048, J-051, J-052, K-120.
- Decide: rechaza mantener los enlaces `[[…]]` en un índice aparte del de aristas (CAP-009) y tres
  vocabularios de tipo de enlace.
- Hoy: tiene que ser.

**3.3** Ningún nombre ni relación es universal: valen dentro de su contexto (el primero es el store),
y cruzar de un contexto a otro es curaduría explícita, nunca igualdad de cadenas.
- Origen: paráfrasis (kimun lo atribuye al dueño como «el principio 1 de todo», sin cita textual).
- Fichas: K-004, K-005, K-013 a K-015, K-066, K-067, K-106, K-107, C-069, C-151.
- Decide: rechaza dar por equivalentes dos tags escritos igual en dos stores sin una equivalencia
  declarada. Y rechaza que la transitividad de una relación sea global en vez de propia de su tipo.
- Hoy: se cumple para tags y tipos de relación (CAP-039, CAP-046).

**4. Toda fuente entra como árbol; el modelo viene después.**
- Origen: contrato (identity.toml); paráfrasis (C-140: «un documento nunca entra crudo, siempre como
  AST»).
- Fichas: D.1.1.

**4.1** Markdown y código siguen el mismo camino, y sldb puede escribir los dos.
- Origen: JP textual (J-066: «es de hecho el caso fácil de lo que ya estamos haciendo con markdown»);
  contrato (C-002).
- Fichas: C-002, C-140, J-066, K-063, K-135, K-142, A-031, P-072.
- Decide: rechaza que el código entre como hechos planos por un lector aparte del árbol que usa
  Markdown (CAP-056 frente a CAP-002).
- Hoy: tiene que ser.

**4.2** Un documento no necesita modelo para existir. El modelo es consecuencia: una familia de nodos
con estructura común se declara como árbol tipado, un nodo puede llevar varias clases (una por eje), y
validar contra el modelo es un paso aparte.
- Origen: paráfrasis (C-125, C-137, JP 2026-11-26/27); JP textual (K-115).
- Fichas: C-125, C-137, J-048, J-051, K-073, K-115, K-155.
- Decide: rechaza que la clase pydantic sea «la única fuente de verdad del esquema» (C-071) y que leer
  un archivo para anclar una parte exija registrarlo bajo un modelo.
- Hoy: tiene que ser. **En disputa** con «no hay documentos sin clase» (K-085): pregunta 2.

**5. Identidad, direcciones y anclas son tres cosas distintas.**
- Origen: paráfrasis (correcciones del dueño en kimun, 2026-11-14; decisión del kernel).
- Fichas: E.1.1, E.2.1, E.3.1.

**5.1** La identidad de algo no es su hash ni su lugar: el hash verifica que no cambió (no dice qué
significa) y la ruta dice dónde está.
- Origen: paráfrasis (K-016, K-100, K-103, C-145).
- Fichas: K-016, K-050, K-060, K-099, K-100, K-103, C-145, C-147, P-089.
- Decide: rechaza un id que cambie al editar el contenido o al mover el archivo.
- Hoy: tiene que ser. Qué es la identidad en positivo no lo puede cerrar el whitepaper: pregunta 1.

**5.2** Una cosa se nombra por direcciones bajo el espacio del store, independientes del disco y nunca
por su posición.
- Origen: JP textual (J-057, sobre la dirección por posición); paráfrasis (J-005, C-118, idea aprobada
  sin gramática).
- Fichas: J-005, J-028, J-057, C-118, C-120, C-192, A-033, P-023.
- Decide: rechaza direccionar ítems de lista por posición (J-057) y que una referencia a través de un
  store enlazado dependa de la ruta en disco (J-028).
- Hoy: en parte.

**5.3** Anclar es fundamentar: el ancla guarda lo que vio de su soporte para comprobar si sigue
diciendo lo mismo. El soporte puede ser una parte de la fuente o el resultado de ejecutar algo.
- Origen: JP textual (K-139: «¿para qué crees que tenemos anchor?»; J-067: «algunos valores hasheados
  pueden venir de ejecutar algo y anchorear su resultado»); contrato (C-154, C-155).
- Fichas: C-154, C-155, C-161, C-170, K-010, K-069, K-139, J-067, K-052.
- Decide: rechaza que un alias que solo resuelve (el `AnchorDoc` de pron) cuente como ancla
  verificable.
- Hoy: se cumple para código y documentos; falta el ancla a un resultado ejecutado (diferida a
  después del refactor, J-077).

**6. Todo cambio se ve, se revisa por un solo camino, y nada se pierde ni se oculta.**
- Origen: JP textual (J-055: «la wea es siempre no perder datos (salvo que sea explícito) y explicitar
  todo»).
- Fichas: F.3, G.1, H.1.

**6.1** Hay una sola lógica de cambio: se ve una diferencia y se revisa, venga de sldb o de afuera.
- Origen: paráfrasis (C-126).
- Fichas: C-126, K-011, K-047.
- Decide: rechaza tener un camino de escritura que revisa y otro que no.
- Hoy: en parte.

**6.2** Nunca se pierden datos salvo pedido explícito. Borrar algo con dependientes no borra en
cascada ni se rechaza: los dependientes quedan marcados sin soporte.
- Origen: JP textual (J-055).
- Fichas: J-055, P-061, K-101, K-124, A-025, C-113.
- Decide: rechaza que al retirar el journal se haya perdido el `--reason` de re-anclajes y cierres
  (K-164). Rechaza también un `delete` que borre a los dependientes o que se niegue a borrar.
- Hoy: tiene que ser.

**6.3** Toda escritura pasa por la operación completa: se propone, sldb valida y acepta o rechaza con
una razón, y recién entonces escribe.
- Origen: paráfrasis (decisión con JP, futuro.md); contrato (C-112, C-124).
- Fichas: C-101, C-112, C-124, P-029, A-006.
- Decide: rechaza que `docs update` escriba sin correr las reglas, y que una relación inválida se
  detecte recién después de escrita (C-101).
- Hoy: en parte.

**6.4** Nada se oculta: que la fuente se haya movido es una alerta y nunca es silenciosa; lo roto es
error; lo desconocido se dice desconocido.
- Origen: paráfrasis (decisión del dueño, 2026-10-19; transparencia en kimun, K-011); JP textual
  («explicitar todo», J-055). La parte de ambigüedad y dato ausente es **candidato** (átomos A-001 y
  A-018, sin JP).
- Fichas: C-157, C-159, C-160, C-179, K-011, K-101, P-087, A-001, A-007, A-018, C-039.
- Decide: rechaza leer un mapa de hashes vacío como «nada cambió» (A-001) y elegir en silencio entre
  dos documentos que calzan con un selector. Y rechaza que un ancla `changed` haga fallar el comando
  o pase sin aviso.
- Hoy: se cumple, salvo la reconexión automática (pregunta 5).

**7. sldb es una base genérica con una sola puerta; el resto se declara encima.**
- Origen: JP textual (J-036: «lo genérico de una DB obviamente va en sldb; deskops, specIR y todo el
  resto son plugins»).
- Fichas: K.1.

**7.1** sldb tiene los mecanismos y los plugins traen el contenido: qué reglas existen, qué es un tipo
de tarea o una notación de dominio lo escriben ellos. El producto no nombra nada de su propio
repositorio.
- Origen: JP textual (J-036). La parte de no nombrar el repo es contrato: **candidato**.
- Fichas: J-036, J-065, J-006, P-015 a P-017, C-006, C-008, C-072, C-180, A-016.
- Decide: rechaza que las notaciones de estándares sigan dentro de sldb (C-105) y que un paquete del
  producto mencione `knowledge/` o `desk/` (C-016).
- Hoy: en parte.

**7.2** Lo modelado se declara como dato en el store (reglas, vistas, notaciones, máquinas de estado), y
lo que vive suelto fuera de un mecanismo declarado entra a ese mecanismo.
- Origen: JP textual (J-054: toda transición pertenece a una máquina; J-078); contrato (C-049, C-104,
  C-189).
- Fichas: J-035, J-054, J-078, C-049, C-104, C-189, A-017, P-062.
- Decide: rechaza un `if` por notación en un resolvedor, un proveedor en Python para una vista y una
  transición que no pertenezca a ninguna máquina de estados.
- Hoy: en parte.

**7.3** El store tiene una sola puerta, la API de sldb, y las caras (CLI, MCP, HTTP) no agregan
operaciones: toda cara tiene su operación.
- Origen: JP textual (J-016: «toda cara tenga su operación»); contrato (C-051, A-008).
- Fichas: J-016, C-024, C-051, C-100, C-114, A-008, P-059, P-065.
- Decide: rechaza que deskops lea `store/io` (C-041) o use funciones de `cli/` como librería (C-017).
- Hoy: tiene que ser.

**8. La lógica del núcleo de sldb es la de kimun, porque lo que viene después va a envolverlo.**
- Origen: JP textual (J-047: «estamos preparando todo lo que viene después a envolverlo»).
- Fichas: J-047, J-053, C-134, C-144.
- Decide: rechaza una página del spec cuya lógica contradiga el núcleo de kimun sin llevarlo antes a
  JP. No obliga a usar Clojure ni a migrar en este refactor (J-053).
- Hoy: tiene que ser.

## 6. Va al spec (how, where, when), colgado del principio que lo justifica

| Bajo | Qué va al spec | Mío | Pregunta |
|---|---|---|---|
| 1.2 | El árbol de Merkle de hashes como forma barata de detectar (JP textual, J-080) | F.2 | how |
| 1.2 | La huella se calcula sobre la forma canónica; formato y compresión no son cambio | F.6 | how |
| 1.2 | Documentos enteros por nodos como segunda función de la persistencia (en disputa) | M.2 | what, 3.er nivel |
| 2.2 | Las aristas estructurales se derivan al leer y no se escriben | B.2.4 | how |
| 2.2 | El estado de un ancla se calcula al leer | E.3.4 | how |
| 2.2 | Canónico no es guardado | B.2.3 | why, 3.er nivel |
| 3.2 | Una arista puede terminar en una sección o un valor | C.1.6 | where |
| 4.1 | Nodos de significado y de superficie separados | D.1.5 | how |
| 4.2 | Cómo se absorbe cada objeto actual en nodos, contenido y relaciones | D.2.3 | how |
| 4.2 | El modelo vive en el store dueño y se hereda | D.2.5 | where |
| 4.2 | Una clase cambiada es otra clase; el cambio de contrato se informa como tal | D.2.4 | what, 3.er nivel |
| 5.2 | Dos espacios de direcciones y una sola gramática (borrador) | E.2.2 | how |
| 5.3 | Una referencia de código se resuelve por nombre, no por línea | E.3.3 | how |
| 6.1 | Clasificar el cambio: texto, datos, contrato o parser | F.4 | how |
| 6.1 | Automatización por etapas, cada una sin las siguientes | N.1 | when |
| 6.2 | Escribir varias cosas es todo o nada | G.3 | how |
| 6.2 | Un conflicto no pisa | G.5 | how_not |
| 6.2 | El pasado se le pregunta a git (en disputa con 6.2: pregunta 7) | M.4 | where |
| 6.3 | Invariantes de un documento en el modelo; entre documentos, reglas | I.1 | where |
| 6.3 | Mundo cerrado dentro de un store | I.3 | how |
| 6.3 | Leer nunca escribe ni reconcilia | G.6 | how_not |
| 6.4 | Una contradicción dentro de un contexto se marca y pide desambiguación | H.5 | what, 3.er nivel |
| 7.1 | Pedir lo genérico a sldb e incorporar hacia adentro lo que nace en un plugin | K.2 | how |
| 7.2 | No escribir a mano lo que se puede derivar | J.5 | how_not, 3.er nivel |
| 7.3 | Operaciones ortogonales: CRUD sobre todo nodo y arista; una navegación | L.3 | how |
| 7.3 | Anillos que importan solo hacia adentro | L.4 | where |
| 7.3 | Una puerta de persistencia y una de grafo, con backend abierto | M.1 | how |
| 7.3 | El motor es dueño de todo el grafo | M.3 | where |
| 7.3 | Interfaces como editores bajo un contrato | K.4 | where |

Fuera de la página y del spec quedan las reglas de trabajo Z.1 a Z.8 (gobiernan cómo se construye),
A.2.1 (por la lectura disputada de P-009, §4.6) y C.2.3 (en disputa con K-038).

## 7. Preguntas para JP

Solo las contradicciones que el whitepaper no puede cerrar sin JP: en las ocho las dos posiciones se
le atribuyen a JP, o la única fuente que podría cerrarla es suya. No incluyo los choques que resuelve
el orden de autoridad (por ejemplo, «dueño del archivo», C-062 contra C-126; o «grafo derivado»,
C-195 contra J-022). Van de a una, en este orden.

1. **Identidad (cierra 5.1).** Las fuentes dan tres respuestas: un id que nace al marcar y no cambia
   (C-145, K-112), la dirección estructural como identidad (C-119), y tus palabras «dejemos de hablar
   de identidad porque confunde» (K-129). ¿Cuál vale para sldb, o es otra?
2. **¿Puede haber documentos sin clase? (cierra 4.2).** En la decisión del kernel quedó «un documento
   no necesita modelo» (C-125). En kimun §18 se te atribuye «todo documento es instancia de una clase;
   lo que no calza se especializa» (K-085). ¿Las dos valen a la vez (por ejemplo, una clase genérica
   de árbol), o una reemplaza a la otra?
3. **Escribir sobre una fuente (cierra 4.1 y el alcance de 6.2).** Los contratos piden ida y vuelta
   exacta (C-001, C-113). La decisión del kernel cita kimun: lectura y generación tienen modelos
   distintos y la ida y vuelta idéntica deja de ser obligación (C-152, K-088). Cuando sldb escriba
   código o Markdown sobre una fuente que ya existe, ¿qué tiene que quedar igual?
4. **Secciones que el modelo no declara (cierra 1.3).** Tu decisión del 2026-10-20 las mantiene como
   error en `lint` y `stores check` (C-162). La decisión del kernel (2026-11-26) dice «no es error ni
   ruido: queda en el archivo» (C-149). ¿La segunda reemplaza a la primera?
5. **Reconexión de anclas (cierra 6.4).** Tu decisión del 2026-10-19 reconecta sola, con alerta,
   cuando hay un único candidato (C-158). La decisión del kernel dice que la reconexión no es
   automática: el sensor propone y alguien declara (C-148). ¿Cuál queda?
6. **Guardar contenido (cierra 1.2).** En kimun: «los hashes existen para detectar mutaciones sin
   guardar el contenido; no se guarda copia por si acaso» (K-081). El 2026-11-27 dijiste que la
   persistencia también tiene que poder guardar documentos enteros por nodos (J-071). ¿Esa segunda
   función es para fuentes que no son de nadie más (por ejemplo, documentos que sldb genera), o
   también para fuentes ajenas?
7. **El motivo de una escritura (cierra 6.2 contra M.4).** El pasado se le pregunta a git (C-085),
   pero al retirar el journal se perdió el `--reason` de re-anclajes y cierres (K-164), y eso choca
   con «nunca perder datos». ¿Ese motivo tiene que guardarse en algún lado?
8. **Persistencia definida.** El 2026-11-26 dijiste «nos falta definir persistencia» (J-049), y el
   2026-11-27, «eso ya está definido» (J-076). No encontré el documento donde quedó. ¿Dónde está?
