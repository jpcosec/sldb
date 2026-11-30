# Segunda revisión de la etapa 1

`lake build` completó los 30 trabajos. Comprobé además en Lean los casos del reloj, la identidad gastada y el orden del cruce.

## 1. Qué pasó con los defectos anteriores

- **Corregidos.** Una proyección exacta ya debe recuperar el grafo leyendo solo la salida. El ancla guarda el contenido y la huella, y el reanclaje deja autor y motivo. `notarCambio` exige sensor. Las relaciones nacen con declaración y autor. Retirar un nodo afecta a sus dependientes y una relación retirada deja de contar como apoyo o equivalencia.
- **Corregidos.** `pedir` ya no admite borrar la historia mediante una función arbitraria. `aceptar` comprueba que la propuesta existe y quién la acepta. El reloj ordena los pasos. Un hecho debe tener un sujeto existente y un cálculo puede leer relaciones y anclas.
- **A medias.** El cruce conserva las causas y la categoría de alcance en ambos órdenes, pero cambia el orden de las causas y puede cambiar la multiplicidad de los hallazgos. La consulta honesta garantiza resultados relativos al predicado elegido, pero no exige evidencia de que se pudo mirar. La medida de pérdida distingue cero de positivo: devolver siempre uno ante cualquier pérdida satisface el contrato.
- **A medias.** La operación de edición está acotada, pero cada entrada aún puede pasar su propia función `comprueba`. La autoría de la acción cambió de «primero que comentó» a «creador del nodo» y sigue sin identificar al declarante de la regla. Se retiraron las pruebas sobre listas de secciones y direcciones de stores, sin traducir todavía esos requisitos.
- **Sin corregir.** Faltan apoyos por hecho e independencia, reglas ejecutables en la red, edición de una sección hasta su archivo, consulta del enlace escrito en el párrafo y reunión de varias fuentes. `Grafo.Bien` sigue admitiendo identidades repetidas. El cálculo ya puede observar un cambio, aunque `anclar` sigue impidiéndole registrar por sí solo la primera lectura.

## 2. Defectos nuevos

- **Todo resultado de `Calculo.derivar` tiene fecha cero.** Se probó en Lean: basta copiar el grafo con reloj cero. `no_mira_calculados` obliga a devolver los mismos hechos y `de_algo` exige que sus fechas sean menores o iguales a cero, incluso para esa copia. El contrato impide fechar un cálculo posterior.
- **Lo calculado puede cambiar quién firma.** `Grafo.creador` busca el primer hecho `.existe` sin exigir `.declarado`. Un recálculo puede anteponer un `.existe` calculado con otro autor. La misma regla pasa a actuar con esa firma y al limpiar vuelve a la anterior. Además, cualquier párrafo creado sirve de regla: `regla_es_nodo` solo prueba que crear un nodo crea un nodo.
- **Rehacer puede perder un resultado.** `actuar .calcular` agrega el texto que entrega quien llama y no guarda qué cálculo lo produjo. Limpiar y recalcular con una función que devuelve la lista vacía pierde ese resultado. `limpiar_y_recalcular` pasa igual: compara dos recálculos con esa función, nunca con el resultado original.
- **Una operación descartada cambia el grafo.** Desde el vacío, avisar de un cambio sin ancla produce `Delta.nada`, pero `aplicar` avanza el reloj y gasta la identidad 0. `sin_ancla_no_siente` solo compara los hechos. Por otra puerta, `actuar .observar` sí agrega una observación sobre un nodo sin ancla ni ejecución identificada.
- **Quitar el último apoyo puede despejar la duda.** Si el párrafo solo alcanza una función movida por una relación, retirar esa relación lo deja sin camino a algo caído. Así deja de estar `enDuda` justo cuando pierde su único respaldo. `caida_baja` presupone el camino y la caída en el mismo grafo, de modo que nunca examina ese paso.

## 3. Las 13 decisiones

La lista mezcla decisiones de JP con requisitos ya escritos (1, 10 y parte de 11). Quedan fuera el ciclo sin apoyo externo, el efecto del retiro de una regla sobre resultados previos, cómo reconocer partes al reingresar y cómo informar un pedido que incumple su condición. También falta acordar qué constituye una unidad de pérdida.

1. Atribuiría el apoyo a cada hecho, como pide `estructuras.md`; el estado del nodo resumiría el de sus hechos.
2. Una conclusión sigue sostenida si conserva una justificación suficiente e independiente; dos pruebas que dependen de la misma versión pierden juntas ese respaldo.
3. Reanclar actualiza la observación; el dependiente requiere revisar si la nueva observación todavía lo sostiene.
4. Sí, un sensor puede observar si identifica la fuente, la regla de lectura y qué vio.
5. Una acción puede corregir dentro de una autorización declarada; una declaración nueva requiere una persona o agente responsable.
6. La acción se atribuye a quien declaró la versión de la regla; el resultado identifica además el cálculo y la ejecución.
7. Conservaría el retiro en la historia y admitiría reactivar por una declaración posterior.
8. Para identidad, sí a simetría y transitividad dentro del mismo contexto, conservando las declaraciones que justifican cada inferencia.
9. Dos ediciones con igual resultado pueden aplicarse sin conflicto de contenido y conservar ambas intervenciones.
10. El criterio P5 ya dice que la sección entra; en un modelo cerrado se informa el error y la política de escritura decide si bloquea.
11. Para la proyección original elegiría bytes idénticos; el criterio P2 ya descarta normalizar espacios, comentarios u orden.
12. El núcleo debe distinguir los efectos de retirar y detectar un cambio; el vocabulario con que se los nombra puede declararse fuera.
13. Limpiaría la vista activa y conservaría la identidad y la historia necesarias para consultar qué se observó o declaró.

## 4. Una frase traducible hoy

`docs/spec/estructuras.md`, «Nodo»: «Tiene identidad propia: estable, única dentro de su store, nunca reutilizada». Para la **unicidad** falta probar que, desde el vacío y tras cualquier secuencia de operaciones, `g.nodos.Nodup`. `identidad_no_se_reutiliza` compara el número nuevo con los anteriores; por sí solo pasaría aunque un paso agregara dos copias de ese número. Las operaciones actuales permiten demostrar la ausencia de duplicados sin decidir cómo se nombran otros stores ni cómo se limpiarán.
