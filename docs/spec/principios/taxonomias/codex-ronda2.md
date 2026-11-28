# Qué es sldb · segunda ronda de Codex

## Whitepaper propuesto

**1. sldb representa documentos, código e interfaces de programa a partir de su estructura, de modo que se pueda trabajar sobre sus partes y volver a la fuente.**  
**1.1.** Una parte puede contener otras partes y relacionarse con ellas, incluso cuando pertenecen a fuentes distintas.  
**1.2.** Un modelo describe la estructura común de una familia de fuentes que ya se puede reconocer.  
**1.3.** Trabajar sobre una fuente comprende leer su estructura y poder expresar un cambio en la superficie de la que provino.

**2. El grafo permite preguntar qué dice una parte y qué se desprende de sus relaciones con otras.**  
**2.1.** Una relación puede referirse a la parte precisa de la que trata, aunque el archivo que la contiene cambie de lugar.  
**2.2.** Una parte tiene sentido en el contexto de su fuente y vincular ese significado con el de otra fuente exige declarar la correspondencia.

**3. Quien consulta una afirmación debe poder distinguir qué declaró alguien, qué contenía la fuente y qué obtuvo sldb al derivarlo.**  
**3.1.** Un ancla conserva qué se observó y dónde comprobarlo, tanto para una parte de la fuente como para el resultado de una evaluación.  
**3.2.** Se puede seguir la parte que importa sin incorporar la fuente entera.  
**3.3.** Descartar lo reconstruible debe dejar intactas las declaraciones y la evidencia necesaria para comprobarlas.

**4. Cuando cambia el soporte de una afirmación, sldb debe hacer visible qué necesita revisión.**  
**4.1.** La vigencia depende de qué se observó, de modo que una variación del texto puede dejar intacto el dato seguido.  
**4.2.** Solo se pierde lo que se pidió perder explícitamente: borrar un soporte conserva sus dependientes y deja constancia de que lo perdieron.

**5. sldb ofrece a proyectos distintos los mismos mecanismos para trabajar sobre sus fuentes y relaciones.**  
**5.1.** Cada proyecto puede declarar con esos mecanismos su propio vocabulario, sus reglas y sus comportamientos.  
**5.2.** La validez de un cambio debe ser la misma por cualquier interfaz que lo solicite.

## Qué respalda cada proposición y qué caso decide

El texto de arriba expresa la identidad propuesta, incluido lo que falta construir. En esta tabla «candidato» significa que la formulación depende de un contrato o de una inferencia sin confirmación suficiente de JP. El resto también espera la revisión del whitepaper. «JP textual» identifica el fragmento literal fechado que sostiene la proposición. La redacción de cada número es de esta ronda. [Metodología y criterio 5W1H+](../metodologia.md) · [Contrato de identidad](../../../../contracts/identity.toml)

| Nº | Origen y fichas | Caso que permite rechazar |
|---|---|---|
| 1 | Contrato, **candidato** para la definición positiva completa (C-001, C-002). JP sí rechazó «un grafo de documentos Markdown» el 27-11-2026 (J-072). | Que un símbolo de Python solo pueda ingresar después de redactarlo como ficha Markdown. Hoy las dos superficies comparten store pero aún carecen de árbol común (CAP-002, CAP-056). |
| 1.1 | JP textual, «a los nodos se le pueden meter cosas adentro. esas cosas pueden tener relaciones tambien» (26-11-2026, J-052). Paráfrasis sobre el enlace de texto, J-048, C-136. | Que un enlace dentro de un párrafo sea invisible para quien consulta las relaciones de esa parte (CAP-009, CAP-038). |
| 1.2 | Paráfrasis de JP, J-048, J-051, C-125, C-137. | Que haga falta inventar una plantilla para reconocer las partes de una fuente nueva. El alcance de «clase» al validar un documento sigue abierto. |
| 1.3 | Paráfrasis del planteamiento de JP sobre escribir código (27-11-2026, J-066), contrato C-028. | Que regenerar la documentación de una función cuente como haber editado esa función (CAP-061). La vuelta exacta se discute abajo. |
| 2 | Contrato de arquitectura, C-089, C-091, C-096. **Candidato** para esta formulación. K-138 atribuye a JP la integración de KGDB, no cada cláusula del ADR. | Que para averiguar qué documentos dependen de un símbolo el consumidor tenga que reconstruir el grafo fuera de sldb, aunque sldb ya conozca las referencias (CAP-041). |
| 2.1 | Paráfrasis de JP, J-005, J-014, J-015, C-122. | Limitar el destino de un enlace al documento entero cuando lo citado es un valor. Una posición que tras reordenar la lista designa otro valor tampoco basta para seguir el anterior (J-057). |
| 2.2 | Paráfrasis de JP en kimun, K-106, K-015, C-151, bajo la dirección de J-047. | Fusionar dos etiquetas locales de stores distintos solo porque ambas se escriben igual (CAP-046). |
| 3 | Paráfrasis y síntesis de agente, **candidato** para el reparto completo (K-029, K-030, K-123, C-078). | Dar por corregida una función porque alguien editó a mano la ficha que selfdoc derivó de ella (CAP-061). |
| 3.1 | Paráfrasis sobre el ancla (K-010, C-154, C-155) y JP textual sobre el segundo caso, «algunos valores hasheados pueden venir de ejecutar algo y anchorear su resultado» (27-11-2026, J-067). | Presentar un alias que todavía resuelve como prueba de que la función sigue diciendo lo mismo. Hoy hay anclas a símbolos y aún falta la del resultado ejecutado (CAP-058, J-077). |
| 3.2 | JP textual, «no todo documento tiene por que ser trackeado por completo» (27-11-2026, J-070, J-071). | Exigir la copia completa del archivo para vigilar el cuerpo de una función. Guardar un documento entero por elección es compatible con este caso. |
| 3.3 | Paráfrasis del núcleo de kimun y de la decisión para sldb, K-032, C-146, C-151. | Guardar la única declaración de un padre de etiqueta en una caché que se puede borrar (CAP-021, CAP-046). |
| 4 | JP textual en kimun, «si se borra un ID estructural que soporta un claim de conocimiento, se declara» (09-10-2026, K-105). Paráfrasis sobre revisar dependencias, K-011, C-126. | Mostrar como vigente el párrafo que citaba una función después de que un cambio externo eliminó la función (CAP-058). |
| 4.1 | Paráfrasis de kimun y contrato, **candidato** para distinguir en general los cambios de texto, dato y contrato (K-060, C-066, C-067, C-168). | Marcar como alterado el valor de un campo por la sola variación del sello de procedencia del documento (C-176). |
| 4.2 | JP textual, «no perder datos (salvo que sea explicito) y explicitar todo» (26-11-2026, J-055). La misma ficha registra la decisión sobre dependientes. | Borrar también las fichas que citaban un tag, o bloquear el borrado pedido solo porque existen esas fichas (P-061). |
| 5 | JP textual, «lo genérico de una DB obviamente va en sldb; deskops, specIR y todo el resto son plugins» (26-11-2026, J-036). | Exigir los tipos de tarea de deskops para validar una relación en un proyecto ajeno (C-072, A-016). |
| 5.1 | Paráfrasis de JP sobre contenido y mecanismo, J-054, J-065, J-078. J-037 es la generalización del agente. | Añadir al evaluador genérico una rama por notación de specIR, cuando lo que cambia es el estándar declarado (C-103, C-104). |
| 5.2 | Paráfrasis de la lectura que JP confirmó sobre las caras, J-011, J-016, C-124. | Que una actualización por MCP deba satisfacer una regla y el mismo cambio por `docs update` la eluda (CAP-026, CAP-048). |

Los cinco enunciados principales explican respectivamente el objeto del sistema, el valor de relacionar sus partes, de dónde viene lo que se sabe, qué obligación nace al perder soporte y para quién sirve el mecanismo. Pasar de archivos a Postgres, cambiar de lenguaje o sustituir las interfaces deja en pie esas cinco pruebas. El vínculo con kimun alcanza la estructura (§2 de su núcleo), el contexto (§1 y §3), el anclaje y la revisión (§2.3–2.41) y la autoridad (§6). La dirección la dio JP el 26-11-2026 (J-047). La frontera entre sldb y plugins y la garantía común de escritura son propias de sldb.

## Correspondencia y destino de la primera ronda

Los números se refieren a las proposiciones efectivamente numeradas en los archivos: 23 en Codex, 59 en Agy y 94 en Claude, incluidas las ocho reglas Z de trabajo. En las columnas de Agy y Claude, «parte» indica coincidencia de alcance limitado. Una mención en las exclusiones o contradicciones de otra versión se identifica como tal. La última columna usa números del **whitepaper**. [Codex](codex.md) · [Agy](agy.md) · [Claude](claude.md)

| Codex y afirmación | Agy | Claude | Pregunta dominante | Destino y diferencia de alcance |
|---|---|---|---|---|
| 1.1 · Fuentes distintas, una estructura operable | 1.1.1, 1.1.2, 1.2.2 | A.1.1, D.1.1 | what | 1. El árbol concreto de entrada va al spec. |
| 1.2 · Familia antes que plantilla obligatoria | Parte de 1.2.2. Modelo opcional solo en contradicción 2 | A.1.3, D.2.1, D.2.2 | what | 1.2 conserva el reconocimiento previo al modelo. |
| 1.3 · Nodos, contenido y relaciones tipadas | 1.2.1, 1.2.3, 1.2.5 | C.1.1–C.1.5, D.2.3 | what | 1.1. Las otras dos hacen explícito que una relación puede ser también nodo. El inventario de objetos va al spec. |
| 1.4 · Leer y expresar el cambio en la fuente | 1.1.2, 1.1.4 | D.1.1, D.1.2, D.1.5. D.1.4 añade exactitud | why | 1.3. Sin escritura de vuelta el usuario solo puede observar desde sldb. |
| 2.1 · Dos espacios bajo el store | 5.1.2 | E.2.1, E.2.2 | how | **Va al spec**, bajo 2.1 y 2.2. Dos espacios es la idea aprobada. La gramática sigue en borrador. |
| 2.2 · Alcanzar y enlazar una parte precisa | 5.1.3, 3.1.5 | C.1.6, E.2.3, E.2.4, E.3.3 | what | 2.1. La resolución por nombre pertenece al spec. |
| 2.3 · Significado local y correspondencia explícita | 1.3.1–1.3.3 | C.2.1–C.2.3, C.1.7 | what | 2.2. El álgebra concreta de un tipo de arista va al spec. |
| 2.4 · El ancla guarda una observación comprobable | 3.1.1. Ejecución en contradicción 9 | E.3.1, E.3.2 | why | 3.1 admite soporte estructural y resultado evaluado. |
| 2.5 · Consultar lo que dice e implica el corpus | Parte de 3.3.1, sobre consistencia | Parte de A.1.4 y B.4.1 | why | 2. Solo Codex formula las dos clases de preguntas como un principio. Compartir producto o explicar una respuesta no equivale a esa distinción. |
| 2.6 · CRUD y navegación común | 5.1.1 | L.3 | how | **Va al spec**, bajo 1.1 y 2. Separa los verbos del nodo, de la arista y del store. |
| 3.1 · Autoridad según origen | 2.1.1, 2.1.2 | B.1.1, B.2.2, B.3.1, B.3.2, J.5 | what | 3. El sello de autor es una realización. |
| 3.2 · Lo reconstruible se puede descartar | 2.1.3, 4.2.3, 5.1.4 | B.2.1, B.2.3, B.2.4, E.3.4 | how_not | 3.3. Rechaza perder la curaduría al borrar la caché. Codex admite guardar índices reconstruibles. |
| 3.3 · Seguir partes elegidas | 2.2.1 | A.1.2, D.1.3, M.2, F.1 | what | 3.2. Copiar una fuente entera es una función secundaria que JP admite. |
| 4.1 · Distinguir qué cambió en lo observado | 2.2.3, 3.1.2, 3.1.3 | B.4.2, E.1.1, E.1.2, F.4, F.6 | how | **Va al spec**, bajo 4 y 4.1, el cálculo y comparación de huellas. El motivo para distinguir cambios queda en 4.1. |
| 4.2 · Revisar dependencias al cambiar la fuente | 3.1.4, 5.3.1 | B.1.2, F.2, F.3 | when / why | 4. El spec decide cuándo disparar y cómo acotar el recálculo. |
| 4.3 · Conservar los dependientes del soporte borrado | 3.2.1, 5.2.1, 5.2.2 | G.1, G.2, H.1 en parte | how_not | 4.2 rechaza el borrado en cascada sin petición. La reconexión de H.1 queda abierta. |
| 4.4 · Invariantes en el modelo, restricciones entre documentos en reglas | 4.2.1 | I.1 | where | **Va al spec**, bajo 2 y 5.2. Distingue qué se puede comprobar localmente de lo que requiere consultar el corpus. |
| 4.5 · Distinguir cambio de fuente e incumplimiento | 3.2.2 | F.5, H.2 | how | **Va al spec**, bajo 4 y 4.1. Allí se definen alerta, error y sus efectos sobre una operación. |
| 5.1 · Mecanismo genérico, contenido de cada proyecto | 4.1.3, 6.1.1, 6.1.2 | I.2, J.3, K.1–K.3 | for_whom / what | 5 y 5.1. Explica por qué pueden usar sldb tanto deskops como specIR. |
| 5.2 · Dependencias hacia los anillos internos | 6.2.1 | L.4 | how | **Va al spec**, bajo 1.2 y 5.2. La lectura básica debe servir antes de aplicar el modelo. |
| 5.3 · Toda interfaz llama a la operación completa | 5.2.4, 6.2.3 | G.4, L.2 | how | **Va al spec**, bajo 5.2. La obligación observable de validez queda en el whitepaper. |
| 5.4 · Comportamiento declarado mediante el mecanismo común | 4.1.1, 6.1.3 | J.1, J.2, J.4, K.2 | how | **Va al spec**, bajo 5.1. Una máquina de estados como documento concreta la capacidad de declarar comportamientos. |
| 5.5 · El repo prueba el producto usándolo | 4.3.3 | Parte de J.5 y K.3 | how | **Va al spec**, bajo 5. La autoaplicación permite probar la generalidad. Claude separa no duplicar lo derivable de no acoplar el producto a su instancia. |

### Qué queda al leer la correspondencia en sentido inverso

«Solo» significa que una versión le da rango de proposición separada con ese alcance. Las tres pueden haber leído la misma ficha. Las filas siguientes recogen coincidencias sin equivalente directo en Codex y cláusulas que se perderían al tomar dos números como sinónimos.

| Tema | Agy | Claude | Qué añade y dónde queda |
|---|---|---|---|
| Misma lógica que kimun | 1.1.3 | O.1 | Ambos lo elevan a principio. En Codex es criterio de compatibilidad para escribir el spec (J-047), sin adoptar una implementación. |
| Clasificaciones simultáneas | 1.2.4 | D.2.6 | Las marcas de varios ejes concretan 1.1 y 2.2. Van al spec de tipos y etiquetas. |
| Una lectura carece de efectos de escritura | 2.2.2 | G.6 | Ambos rechazan reconciliar al consultar. Codex lo había dejado como candidato. Va al contrato de lectura bajo 3.3 y 4.2. |
| Desconocido, ambiguo, caído o contradictorio | 3.2.3, 3.2.4 | H.3–H.6 | Coinciden en hacer visible la falta de evidencia. Claude distingue además continuar con lo disponible. La respuesta para cada caso va al spec bajo 3 y 4. Un store enlazado ausente y un predicado inválido requieren diagnósticos distintos. |
| Autoridad para establecer verdad | 3.3.1, 3.3.2 | B.4.1 | Ambos rechazan dar por probado lo que produjo un motor. Solo Agy exige expresamente justificar **toda** respuesta y excluye autenticar actores. Codex limita 3.1 a lo que se presenta como anclado. |
| Regiones opacas | 3.3.3 | Parte de D.1.3 y D.1.4 | Solo Agy exige, como principio, conservar y anclar la región opaca sin interpretarla. Preservarla al editar cae bajo 4.2. Que toda región deba anclarse sería más fuerte que 3.2. |
| Instrucciones y datos comparten lenguaje | 4.1.2 | Sin número, excluido como forma de kimun | Solo Agy exige homoiconicidad para sldb. Que las reglas sean inspeccionables sirve a 5.1 sin obligar a usar el mismo lenguaje para programas y datos. |
| Predicados, resultados y mundo cerrado | 4.2.2, 4.2.3 | I.3, E.3.4 | El mundo cerrado y el estado calculado tienen paralelo. Solo Agy hace constitutivo un único lenguaje estratificado para todas las consultas y el paso a kimun. Va al spec de evaluación bajo 2 y 3. |
| Especialización y evolución de clases | 4.3.1, 4.3.2 | Parte de D.1.3; D.2.4 | Ambos mantienen la clase anterior hasta reclasificar. Solo Agy da a la especialización rango de respuesta general ante un desajuste. Codex deja abierto qué cuenta como clase al ingresar una fuente. |
| Atomicidad, conflicto y deshacer | 5.2.3 | G.3, G.5 | Coinciden en el efecto de un fallo parcial. Claude da número propio a no sobrescribir un conflicto. El protocolo de lotes va al spec bajo 4.2. |
| Automatización por etapas | 5.3.2 | N.1 | Coinciden en independencia de etapas. Claude explicita que el aviso puede activar un agente. En Codex la secuencia va al spec bajo 4. J-038 es paráfrasis y J-039 es lectura del agente sobre la independencia. |
| API, backend y política del núcleo | 6.2.2, 6.2.4, 6.2.5 | L.1, M.1 | Ambos piden puertas públicas para store y persistencia. Solo Agy eleva a proposición separada que el núcleo reciba su política sin estado global oculto. Va al spec bajo 5.2. |
| Permisos y editor | 6.2.3 en parte | K.4 | Solo Agy incluye aquí que el operador fija el permiso. Solo Claude exige un contrato común de editor y asigna qué interfaz dibuja o edita. Son obligaciones distintas del spec bajo 5.2. |
| Federación | 6.3.1, 6.3.2 | D.2.5 | Ambos exigen autonomía y dueño del modelo. Solo Agy añade explícitamente enlaces directos sin herencia transitiva oculta. Va al spec bajo 2.1 y 2.2. |
| Escritura exacta en la superficie | Parte de 1.1.2 y 3.3.3; conflicto 3 | D.1.4 | Solo Claude exige en el cuerpo retorno byte a byte del valor y rangos exactos. Codex y Agy dejan abierta la exactitud general. |
| Motor de grafo e historia | Parte de 6.2.4; conflictos 10 y 12 | M.3, M.4 | Solo Claude da rango de proposición al motor externo dueño del grafo entero y a Git como sede del pasado. Una puerta intercambiable no decide ninguno de los dos. Van al spec bajo 2 y 3. |
| Cuatro funciones y cuatro exclusiones | Parte de 3.1.2 y 1.1.1 | E.1.2, A.2.1 | Solo Claude enumera conjuntamente id, contenido, hash y embedding, y separa como proposición las exclusiones de editor, exportador, generador y base de grafos. Sirven como pruebas de 1 y 4.1. |
| Trabajo del equipo | Parte de 6.2.1; resto en exclusiones | Z.1–Z.8 | Solo Claude numera en bloque criterios de identidad, puertas de prueba, segundo caso, código limpio, retirada de legado, ADR, secuencia y crítica independiente. Son criterios de producción y revisión del spec. |
| Alcances propios dentro de un enunciado compartido | 5.1.4 y 6.2.1 | B.2.4 y L.4, respectivamente | Solo Agy incorpora como norma el filtro por defecto de aristas autoradas y une reparar un cambio en su unidad con el orden de anillos. Codex y Claude tratan filtro, unidad extraíble y dirección de dependencia como decisiones diferentes. |

### Incompatibilidades que cambian el veredicto

| Caso | Qué versión permitiría o rechazaría el caso |
|---|---|
| Se guarda por rendimiento un índice que se reconstruye por completo. | Codex 3.2 permite materializarlo. Agy 4.2.3 prohíbe persistir hechos derivados y aplica esa regla a resultados de reglas, vistas y consultas. Para una vista materializada, las dos lecturas dan respuestas distintas. Claude B.2.1 exige poder regenerar; I.3 prohíbe guardar el resultado del evaluador. C-079, C-181 y P-068 no hablan de la misma clase de dato. |
| El modelo encuentra un encabezado que no declara al editar un documento tipado. | Claude D.1.3 permite dejarlo en la fuente sin error. Agy registra el conflicto 4 sin fijar esa conducta general. Codex 1.2 admite entrar sin modelo, pero no deduce de ello cómo validar contra un modelo elegido. C-149 y C-162 decidirían distinto ante el mismo encabezado. |
| Una regeneración conserva el significado pero cambia la expresión. | Claude D.1.4 exige exactitud para el valor autorado y los rangos de edición. Codex 1.4 y Agy 1.1.2 exigen volver a escribir sin fijar igualdad de bytes para toda generación. Las tres reconocen el choque de C-113 con C-152. Falta delimitar las dos operaciones antes de extender el ejemplo del campo literal. |
| Tras un renombre hay exactamente una coincidencia para el ancla anterior. | Claude H.1 exige que alguien declare continuidad. Agy 3.2.1 exige visibilidad y deja la reconexión en su conflicto 5. Codex 4.3 también deja el caso abierto. C-158 admite reconectar y avisar, mientras C-148 reserva declarar continuidad a un actor. |
| Una regla puede explicar su resultado, pero una búsqueda de similitud solo devuelve candidatos. | Agy 3.3.1 da por cumplida la trazabilidad de toda respuesta. Codex 2.5 no acepta que explicar reglas y caminos pruebe esa garantía para las búsquedas. Claude B.4.1 limita la autoridad de los resultados sin afirmar esa cobertura universal. CAP-048 acredita la explicación de reglas, CAP-055 acredita emparejamiento difuso. Es una diferencia de alcance y de evidencia actual. |

Varias tensiones de los anexos **son compartidas por las tres lecturas**. Por ejemplo, ninguna prueba que el id opaco sea la identidad decidida por JP. Tampoco hay que convertir en disyuntiva guardar partes por defecto y poder guardar un documento entero por elección: J-070 y J-071 afirman ambas cosas. Las propuestas antiguas sobre historia, autoridad semántica, proveedores de vistas y compatibilidad de ids siguen documentadas en los anexos originales. El whitepaper no necesita elegir un motor, un formato de historial ni una sintaxis para formular sus obligaciones.

## Preguntas que sí requieren a JP

1. **Al reordenar una lista o renombrar una función, ¿qué evidencia autoriza a sldb a afirmar que la parte seguida sigue siendo la misma?** La posición puede designar otro valor. Para el renombre único, las fuentes permiten reconectar y avisar o exigen que alguien declare continuidad. La pregunta es por esa garantía, antes de elegir un formato de id (J-057, K-129, C-119, C-145, C-148, C-158).
2. **Al editar una fuente autorada, ¿qué debe conservarse exactamente, y hasta dónde alcanza esa garantía cuando se genera otra expresión desde el mismo modelo?** La respuesta decide si una regeneración fiel al contenido que altera forma o espaciado cumple el contrato en ese caso (C-001, C-113, A-025, C-152, K-028).
3. **Cuando un documento ya tiene modelo y contiene una sección que ese modelo no declara, ¿qué compromiso asumió el modelo sobre esa sección?** Una decisión la conserva fuera del grafo y otra la trata como incumplimiento que bloquea la escritura. Reconocer una fuente antes de tiparla no resuelve este caso (C-125, C-149, C-162, K-085).
