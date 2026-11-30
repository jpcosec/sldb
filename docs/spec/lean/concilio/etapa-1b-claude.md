# Revisión de la traducción a Lean, etapa 1b (Claude)

Compila (`lake build`, 30 trabajos). Lo que digo "comprobado" lo probé con archivos de prueba
aparte, que borré.

## 1. Mis defectos de la primera vuelta

**Bien corregidos**
- `anclar` guardaba el lugar y no lo visto: ahora el ancla y el hecho llevan contenido y huella.
- Relación sin autor: `relacionar` deja un hecho declarado, y `desde_vacio_relsDeclaradas` lo
  prueba para todo grafo alcanzable.
- Retirar no bajaba la consecuencia: `caido` incluye retirado, y las relaciones retiradas no
  cuentan. "Desapareció" tiene su dicho (`cambio none`).
- La autoría era hipótesis: `paso_autoria` y `desde_vacio_autoria` la prueban para todo paso.
- Las listas de operaciones a mano: `Op` es cerrado y `paso` las recorre todas.
- `pedir_igual_por_toda_entrada` (era `rfl`) salió; `pedir` recibe una `Op`, no una función libre.
- `stores_distintos`, `Entrada`, `Modelo`, `Direccion` salieron. `resolver` ya quita repetidos.
- `Bien` ahora pide que los hechos hablen de algo que existe y que el reloj sea mayor que todo.
- El contrato de proyección ya no se cumple ignorando el texto (`se_recupera`, `entra_lo_leido`).
- El eje "cruce" ya no devuelve `parte` cuando uno no pudo mirar.

**A medias**
- *Sensor que no compara.* Ahora no siente sin ancla y rechaza la misma huella. Pero la huella
  sigue sin ser función de contenido y regla: `anclar` acepta cualquier `huella` con cualquier
  `contenido`, y `notarCambio` recibe la huella nueva de quien llama. Los dos teoremas
  (`misma_huella_no_es_cambio`, `sin_ancla_no_siente`) validan una entrada, no un sensor.
- *Reanclar limpia a los dependientes.* Sigue igual, ahora dicho (decisión 3).
- *`actuar`.* La regla retirada ya no actúa y el autor es el creador. Pero el efecto, el sujeto y
  el texto los pone quien llama (ver 2.7).
- *`nodos_permanecen` y "nunca reutilizada" valen porque no hay limpieza.* Ahora lo dice el
  comentario, pero el teorema sigue sin probar nada hasta que exista esa operación (decisión 13).
- *Medir la pérdida.* `perdida` solo tiene contenido en cero (`mide`). "Midiendo cuánto" no.
- *`relacionar_no_toca_otro_tipo`* sigue siendo un filtro de lista, ahora con comentario honesto.
- *Un texto exacto.* `identidad_exacta` solo muestra el contrato con `T = Grafo`. Nada muestra
  que exista una proyección exacta a texto, ni qué es una sección.

**No corregidos**
- `fusionar` supone las mismas claves en las tres versiones, y `base` no se une al ancla.
- "En qué se apoya" y "papel" siguen fuera de `Hecho`. La duda sigue en el nodo.
- Lo que un nodo lleva, juntar y sintetizar, familias, "cada cosa se dice una vez".
- El modelo cerrado: ahora es pregunta (decisión 10), ya no una contradicción entre archivos.

## 2. Defectos nuevos

1. **Todo `Calculo` solo puede derivar hechos con `cuando = 0`.** Comprobado. `no_mira_calculados`
   iguala `derivar g` y `derivar g'` aunque difieran en `reloj`; `de_algo` exige
   `h.cuando ≤ g.reloj`. Tomando `g' = {g with reloj := 0}`, todo hecho derivado tiene
   `cuando ≤ 0`. Efecto: lo calculado nunca dice cuándo se calculó, y `recalcular_idempotente`
   vale en parte porque nada calculado puede ser nuevo. Arreglo: que `paso` ponga el `cuando`.
2. **`Alcance.junta` no es simétrica**, y el README dice que lo es. Comprobado:
   `nada ["a"] ⊔ nada ["b"] = nada ["a","b"]` pero al revés da `["b","a"]`. Lo mismo para
   `parte`, y `hallado` del cruce sale en el orden de `a`. No hay teorema "no depende del orden".
   Es cierto salvo permutación; hay que decirlo así o usar conjuntos.
3. **`Honesta` la cumple una consulta evasiva.** Comprobado: la que siempre responde
   `{hallado := [], alcance := parte []}` (o `nada []`) es honesta, porque `parte` y `nada` no
   tienen obligación. No hay nada que diga cuándo debe decir `nada` (le faltó una ancla), que es
   el caso de criterios P8. `vacio_y_todo_es_no_hay` es correcto pero nunca se activa.
4. **`movido` no se deshace.** Comprobado: ancla con huella 5, cambio a 6, luego se avisa 5 de
   nuevo; sigue movido. Avisar la huella original es un no-op, y nada anula el cambio viejo.
   estructuras.md: lo observado "vale mientras coincida con lo de afuera". Hoy solo `reanclar`
   limpia, así que "volvió a como estaba" no se puede decir.
5. **Una operación que no cumple su condición "no hace nada", pero gasta identidad y reloj.**
   Comprobado con `crearNodo (calculo _)`. Y no se distingue de una que sí hizo algo: `paso`
   devuelve un grafo, sin señal. Las pruebas de vida (`reanclar_mismo_nodo`, `retirar_se_ve`)
   existen para algunas operaciones, no para `relacionar` ni `decir`. "No elegir en silencio"
   (P8) no se aplica a las propias operaciones.
6. **`actuar` permite poner palabras en boca de otro.** Cualquiera que llame `actuar r ef s t`
   deja un hecho firmado por quien creó `r`. Con `ef = observar` es un hecho observado, firme e
   imborrable, que nadie vio. `actuar_autor` certifica la firma. Principio 6: "todo lo dicho es
   dicho por alguien". Mientras la regla no sea contenido de la red, el autor no tiene
   respaldo. Además cualquier nodo con creador es "regla": no hay nada que haga de un nodo una
   regla.
7. **El sistema no puede crear nada.** `crearNodo`, `anclar`, `reanclar`, `retirar`, `aceptar`
   rechazan al cálculo, y `actuar` solo agrega un `.texto`. El ciclo del principio 4 (la acción
   corrige) no se puede escribir: ninguna acción crea nodos, relaciones ni anclas. Está
   implícito en las decisiones 4 y 5, pero no como límite del modelo.
8. **`caida_baja` es la definición** (`⟨a, hn, hc⟩`). `cambio_mueve` y `cambio_es_local` sí
   tienen contenido, y `cambio_es_local` ya no es trivial. Pero el nombre `caida_baja` promete
   más.
9. **`enDuda` incluye al propio nodo caído** (`aqui`): un nodo retirado o movido "está en
   duda". Mezcla "cayó" con "depende de algo caído".
10. **`tirar_todo_no_es_exacta` vale solo para `T = Unit`**: es el principio del palomar.
11. **`Calculo` no puede leer lo calculado.** Una derivación sobre otra derivación (un índice
    de un índice) no se puede escribir. El spec no lo prohíbe.

## 3. Las 13 decisiones

Están bien planteadas, salvo que 4, 5 y 6 se pisan (autoría de lo que hace el sistema) y 13
junta dos cosas (qué se quita y qué se conserva). Faltan estas:

14. La huella, ¿es función de contenido y regla, o la trae el sensor?
15. Volver a lo visto, ¿anula un cambio?
16. ¿Qué hace de un nodo una regla?
17. Una operación que no cumple su condición, ¿se informa, y consume identidad y reloj?
18. `descartar` no tiene autor ni deja rastro; `aceptar` conserva la propuesta.
19. ¿Una derivación puede leer otras derivaciones?
20. Los hechos no tienen identidad: `aceptar` y `descartar` los nombran por valor.

Mis respuestas, una línea cada una:
1. La duda es del nodo. El hecho vale mientras su nodo no esté en duda; cambiar `estructuras.md`.
2. Tres estados: firme; suelto (un apoyo caído y otro firme); en duda (todos caídos).
3. No limpia. Cada dependiente sale de la duda con una revisión declarada sobre él, con autor.
4. Sí observa, solo con `notarCambio`, y su autor es quien declaró el sensor.
5. Sí puede declarar, firmado por quien declaró la regla y enlazado a ella; es declarar por
   delegación.
6. Firma quien declaró la regla; el hecho es `calculado` y apunta a la regla.
7. No es definitivo: un hecho `repuesto` más nuevo anula el retiro; nada se borra.
8. Cada dirección se declara. La equivalencia cerrada es un hecho calculado, no declarado.
9. Dos ediciones iguales convergen y no chocan. Cambiar la frase del spec.
10. Se informa. Que además impida escribir lo decide una regla, no el modelo.
11. Una normalización que la proyección declara; byte a byte es la normalización identidad.
12. Sí: son el protocolo del núcleo. Texto libre para todo lo demás.
13. Archivar, no borrar: el nodo sale del grafo vivo, sus hechos firmes quedan en la historia, la
    identidad no se reutiliza.
14. La trae el sensor, pero la regla del ancla la define: misma regla y mismo contenido, misma
    huella.
15. Sí. Notar la huella vista anula el cambio, con autor; el cambio viejo queda dicho.
16. Un nodo con una relación declarada "es regla" hacia lo que hace; sin eso, no actúa.
17. Se informa, y no gasta identidad ni reloj.
18. Descartar deja un hecho declarado "descartó"; aceptar conserva la propuesta.
19. Sí, en capas, sin ciclos.
20. Los hechos llevan identidad, igual que nodos y relaciones.

## 4. Sin traducir y traducible hoy, sin esperar decisión

- **"Dos apoyos solo cuentan como dos si son independientes: si los dos dependen de lo mismo,
  caen juntos"** (fundamentos, fuente de apoyo). Teorema sobre lo que ya existe: dos nodos que
  alcanzan el mismo nodo caído están en duda, y ninguno es `tieneApoyoFirme` del otro.
- **"Algunos nodos quedan sin ningún apoyo. Otros se sostienen por otro lado. La mayor parte no
  tiene camino"** (README, "Cuando el afuera se mueve"). Tres zonas y un teorema de que son
  exhaustivas y no se pisan. Los nombres los decide la decisión 2; la partición, no.
- **"Sobre lo observado manda el archivo"** (README, Nivel 2). Definir `valorVisto n` como el
  contenido de `anclaVigente n` y probar: notar un cambio no lo cambia, reanclar lo pone, y
  ningún cálculo ni propuesta lo toca.
- **"Se sabe de inmediato en qué lugares está escrita"** (README, "Entrar y volver a salir").
  Una consulta honesta: los anclajes vigentes de los nodos relacionados con un tipo dado, que es
  un parámetro como `apoyo`.
- **"Responder 'nada cambió' sin huellas con qué comparar"** (criterios, P8). Una consulta
  concreta de cambios que no puede decir `todo` si a algún nodo le falta ancla. Exige además
  arreglar 2.3 (`parte` y `nada` con motivo no vacío).
- **El reloj** (estructuras, "cuándo"). `reloj` sube en cada paso, y los hechos nuevos llevan
  el reloj actual. Es lo que arregla 2.1.
- **`anclaVigente` es la de mayor `cuando`.** `Bien` no pide que `anclas` esté ordenada y
  `anclaVigente` usa `find?`. Con el invariante el teorema se prueba.
- **Una proyección exacta a texto** para un caso mínimo (una lista de nodos como texto), para
  que el contrato no quede probado solo con `T = Grafo`.
