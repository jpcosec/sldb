# Revisión de la traducción a Lean · Etapa 1

`lake build` completó los 28 trabajos. El problema principal está en qué modelos pasan las pruebas. Uno puede perder todo el texto y aun así satisfacer el contrato de proyección exacta.

## 1. Mal traducido

- **Proyección.** «Si es exacta, volviendo y comparando» (`estructuras.md`). En `Proyeccion.Exacta`, tómese `T = Unit`, `salir` constante, `conserva = id` y `entrar` que devuelve el grafo recibido e ignora el texto. Cumple las cuatro leyes: al volver ya tiene el original y solo hay un texto posible. Dos grafos con hechos distintos quedan indistinguibles al salir. Hace falta que lo prometido se pueda recuperar de la salida.
- **Observación.** «El contenido de la parte y su huella» (`estructuras.md`). `Grafo.anclar` guarda la dirección como contenido del hecho (`.texto donde`). «sldb siente del afuera solo lo que tiene sensor» (`principios/README.md`), pero `Grafo.notarCambio` acepta cualquier identidad. En el grafo vacío, `movido` da por movido hasta un nodo inexistente: la condición sobre todas sus anclas se cumple al no haber ninguna.
- **Autoría.** «Una relación registrada sin autor» es un caso rechazado (`criterios.md`, P6). `Grafo.relacionar` crea la relación sin autor y `Grafo.mismaQue` la da por válida sin declaración. `Grafo.declaroA` toma al primero que declaró *algo acerca de* la regla. Si Ana comentó la regla y Luis la declaró después, `Grafo.actuar` firma por Ana, contra «quien declaró la regla que la disparó» (`fundamentos.md`, P4).
- **Retiro.** «Se declara borrado y la consecuencia baja» (`criterios.md`, P7). `Grafo.retirar` deja la marca, pero `Grafo.enDuda` solo busca cambios observados de huella. Retirar el único apoyo deja al dependiente en el mismo estado. Una relación retirada también sigue contando en `seApoya` y `Grafo.mismaQue`.
- **Consulta.** «Una respuesta dice hasta dónde miró» (`fundamentos.md`, P8). En `Eje.cruce`, un eje con alcance parcial cruzado con otro que no pudo mirar da alcance parcial. Al invertirlos da «nada». Se pierde la causa del segundo eje y el diagnóstico depende del orden de la pregunta.

## 2. Vacío o tramposo

- `lo_que_sobra_entro` prueba que un elemento filtrado de una lista ya estaba en esa lista. Una importación que descarte todas las secciones desconocidas seguiría pasando: el enunciado nunca mira el grafo resultante.
- `pedir_igual_por_toda_entrada` ignora la entrada y recibe de antemano la misma comprobación. Tampoco protege la historia: `pedir` permite una comprobación siempre verdadera y un cambio que devuelve el grafo vacío. Así se borran hechos declarados sin contradecir `firmes_permanecen`, que solo enumera ciertas operaciones.
- `aceptar_conserva_propuesta` vale para cualquier hecho presente. `Grafo.aceptar` admite incluso un hecho inventado que jamás se propuso. `aceptar_autoria` exige por hipótesis que el firmante no sea un cálculo, pero la operación acepta ese firmante.
- `stores_distintos` distingue dos pares con distinto primer campo. `Direccion` no participa en `Relacion`: el teorema no permite declarar ni consultar una equivalencia entre stores. `noHay_no_es_noSeMiro` distingue dos etiquetas aun si una consulta responde siempre «miré todo» sin mirar nada.

## 3. Falta

- `estructuras.md`, Hecho: «en qué se apoya, si se apoya en algo». Los apoyos de `seApoya` unen nodos. Dos hechos sobre el mismo nodo no pueden perder apoyos por separado. Tampoco se comprueba la independencia que exige `fundamentos.md`: «si los dos dependen de lo mismo, caen juntos».
- `estructuras.md`, Ancla y Proyección: «con autor y motivo» al reanclar y «si pierde algo, midiendo cuánto». Falta el motivo. `Proyeccion.Pierde` detecta un par de listas de hechos distintas, sin medir pérdida ni contemplar una diferencia solo de relaciones.
- `fundamentos.md`, P4: «una regla, un modelo o una acción son nodos como los demás». `Modelo` está fuera del grafo y `actuar` recibe el efecto desde fuera. Falta una acción que consulte una regla de la red, la ejecute y deje un resultado atribuible a esa regla.
- `principios/README.md`: «se lo recupera entero o por secciones» y «se cambia el nodo y se proyecta de nuevo a su archivo, sin tocar el resto». `fusionar` presupone partes ya identificadas. Falta probar el recorrido desde un nodo editado hasta el archivo resultante, incluidas las partes que carecen de ancla.
- `criterios.md`, P1: «el enlace que el autor escribió dentro del párrafo» debe aparecer al consultar sus relaciones. Falta una lectura que produzca ese enlace. En el ejemplo del plazo de devolución del README, también falta recuperar los tres lugares desde una sola afirmación.

## 4. Sobra

- `Hecho.autoriaBien` prohíbe a un cálculo firmar una observación. El spec reserva la declaración de equivalencia a personas o agentes y admite sensores automáticos. Esa prohibición adicional necesita decisión.
- `Calculo.derivar` solo recibe una lista de hechos. Dos grafos con iguales hechos y distintas relaciones deben producir el mismo cálculo con esa función. El spec admite rehacer índices y respuestas que dependen de las relaciones.
- `Grafo.actuar` presupone tres efectos posibles. Su comentario trata el rechazo como cuarto efecto ya resuelto por `pedir`. El spec deja el hook sin definir y `pedir` ni siquiera identifica qué regla rechazó la edición.

## 5. Decisiones que le tocan a JP

- `fusionar` acepta en silencio dos ediciones iguales sobre la misma parte. El texto pide mostrar el choque «si tocaron lo mismo». JP debe decidir si basta el mismo resultado o si importa registrar las dos intervenciones.
- `movido` da prioridad al ancla cuando cambio y reanclaje llevan la misma fecha. Si ocurrieron en orden inverso, oculta el cambio. Hace falta decidir qué orden cuenta cuando dos operaciones comparten fecha.
- `Grafo.Bien` admite identidades repetidas y hechos sin sujeto existente. El spec ya exige identidad única. Lo que JP debe fijar es la frontera: ¿una entrada inválida se rechaza o se guarda como hallazgo sin incorporarla al grafo válido?

## 6. Respuestas a los puntos abiertos

- **Exactitud y reingreso.** La opción «salvo espacios» ya la rechaza `criterios.md`, P2. Para la proyección original elegiría igualdad de bytes, incluidos comentarios y orden. Reconocería las partes mediante la correspondencia guardada al salir. Si una edición externa vuelve ambigua esa correspondencia, pediría reanclaje explícito.
- **Partes contenidas, juntar y sintetizar.** «Cada parte marcada da un solo nodo» ya decide el primer caso: marcar solo el padre da uno. Marcar también el hijo da otro. Una máquina puede sugerir que dos fuentes dicen lo mismo. Una declaración de persona o agente debe reunirlas y conservar el camino hacia cada fuente.
- **Valor actual, escritura y choque.** El archivo dice qué hay ahora. La última lectura dice qué se vio por última vez. Si faltó leer, hay que mostrarlo. Comprobaría la versión al escribir y, ante un fallo entre archivo y grafo, dejaría visible cuál cambió. Ante ediciones incompatibles, conservaría ambas para que quien resuelva elija o combine.
- **Apoyos, ciclos y formato.** Distinguiría un apoyo afectado de una conclusión sin apoyo suficiente. Una alternativa cuenta si basta por sí sola y sigue vigente. Una prueba sobre la versión vieja sostiene esa versión. Un ciclo sin respaldo externo al ciclo no se justifica a sí mismo. Un cambio de formato mueve el apoyo si cambia lo que la regla del ancla prometía observar.
- **Autor y hooks.** La firma de la acción ya está fijada por P4. Registraría además la ejecución que produjo el resultado. Para los hooks propondría un disparador declarado, una condición consultable y controles de autor, alcance y origen antes del efecto. Retirar la regla detendría ejecuciones nuevas y mantendría visibles las anteriores con la versión que las autorizó.
- **Familias, ontología y papel.** Declararía las diferencias de una variación y los requisitos que hereda. Componer reúne partes y expone incompatibilidades. Para los tres puntos semánticos, usaría dominio y rango para comprobar por defecto, vincularía la forma textual con la del grafo mediante una proyección y dejaría al núcleo ejecutar reglas declaradas por el proyecto. Ante un desajuste, una observación queda vieja, un requisito puede estar incumplido y una decisión puede requerir revisión.
