/-
  Principio 2: entre signo y símbolo no hay un paso natural, lo fijan reglas.

  "Cada proyección dice con qué reglas se hace, y por eso se puede comprobar volviendo."
  (`docs/spec/principios/fundamentos.md`, principio 2)

  estructuras.md, "Proyección": toda proyección dice con qué reglas se hace, qué conserva
  (todo, o una parte) y cómo se comprueba: "si es exacta, volviendo y comparando; si pierde
  algo, midiendo cuánto".

  Aquí no hay modelo de referencia de un texto: el paso entre texto y grafo es arbitrario, y
  eso es lo que dice el principio. Se fija el contrato que toda proyección cumple.

  El contrato exige que lo conservado se pueda recuperar leyendo solo el texto que salió. Sin
  eso, una proyección que tira todo y "vuelve" porque todavía tiene el grafo original en la
  mano pasaría la comprobación (concilio, etapa 1).
-/
import SldbSpec.Basico

namespace SldbSpec

/-- Una proyección hacia textos de tipo `T`. `salir` no devuelve un grafo: proyectar no
    cambia la red. -/
structure Proyeccion (T : Type) where
  /-- Qué conserva del grafo: la parte que la proyección promete no perder. -/
  conserva : Grafo → Grafo
  /-- Sacar lo de adentro. -/
  salir : Grafo → T
  /-- Leer un texto: lo que el texto, por sí solo, dice del grafo. Son las reglas con que se
      vuelve. -/
  leer : T → Grafo
  /-- Volver a entrar un texto, quizá editado, sobre el grafo que había. -/
  entrar : T → Grafo → Grafo
  /-- Cuánto pierde al sacar un grafo. -/
  perdida : Grafo → Nat

/-- Lo que toda proyección cumple, pierda o no. -/
structure Proyeccion.Comprobable {T : Type} (p : Proyeccion T) : Prop where
  /-- Lo conservado se recupera leyendo solo el texto que salió. -/
  se_recupera : ∀ g, p.leer (p.salir g) = p.conserva g
  /-- Al entrar un texto, lo conservado pasa a ser lo que el texto dice. -/
  entra_lo_leido : ∀ t g, p.conserva (p.entrar t g) = p.leer t
  /-- Salir y volver a entrar sin tocar nada deja el grafo como estaba, con las mismas
      identidades. -/
  ida_y_vuelta : ∀ g, p.entrar (p.salir g) g = g
  /-- La medida de pérdida es cero justo cuando no se pierde nada. -/
  mide : ∀ g, p.perdida g = 0 ↔ p.conserva g = g

/-- Dos grafos que dan el mismo texto conservan lo mismo: lo que distingue a uno del otro
    es, entero, lo que la proyección dijo que perdía. -/
theorem mismo_texto_mismo_conservado {T : Type} (p : Proyeccion T) (h : p.Comprobable)
    (g g' : Grafo) (e : p.salir g = p.salir g') : p.conserva g = p.conserva g' := by
  rw [← h.se_recupera g, ← h.se_recupera g', e]

/-- Una proyección exacta no pierde nada. -/
def Proyeccion.Exacta {T : Type} (p : Proyeccion T) : Prop :=
  p.Comprobable ∧ ∀ g, p.conserva g = g

/-- En una proyección exacta, el texto que sale basta para reconstruir el grafo entero. -/
theorem exacta_reconstruye {T : Type} (p : Proyeccion T) (h : p.Exacta) (g : Grafo) :
    p.leer (p.salir g) = g := by
  rw [h.1.se_recupera, h.2]

/-- En una proyección exacta, dos grafos distintos nunca dan el mismo texto. -/
theorem exacta_distingue {T : Type} (p : Proyeccion T) (h : p.Exacta) (g g' : Grafo)
    (e : p.salir g = p.salir g') : g = g' := by
  have := mismo_texto_mismo_conservado p h.1 g g' e
  rw [h.2, h.2] at this
  exact this

/-- En una proyección exacta, entrar un texto deja el grafo que ese texto dice. -/
theorem exacta_entra {T : Type} (p : Proyeccion T) (h : p.Exacta) (t : T) (g : Grafo) :
    p.entrar t g = p.leer t := by
  rw [← h.2 (p.entrar t g), h.1.entra_lo_leido]

/-- Una exacta mide pérdida cero siempre. -/
theorem exacta_no_pierde {T : Type} (p : Proyeccion T) (h : p.Exacta) (g : Grafo) :
    p.perdida g = 0 :=
  (h.1.mide g).mpr (h.2 g)

/-! ## La proyección por la estructura original -/

/-- Entrar un documento entero y sacarlo por la estructura con que entró.
    `entrar` devuelve el grafo y el nodo raíz del documento. -/
structure ProyeccionOriginal (D : Type) where
  entrar : D → Grafo → Grafo × Ident
  salir : Grafo → Ident → Option D

/-- "Esa devuelve el documento tal como estaba" (README, "Entrar y volver a salir").

    DECISIÓN PENDIENTE: qué tan exacto es "como estaba". Aquí es igualdad en `D`. Elegir `D`
    es la decisión: los bytes del archivo, o el texto con alguna normalización que la
    proyección declare. `docs/spec/principios/criterios.md`, principio 2, rechaza una
    proyección que "cambia espacios, comentarios u orden". -/
def ProyeccionOriginal.Devuelve {D : Type} (p : ProyeccionOriginal D) : Prop :=
  ∀ d g, p.salir (p.entrar d g).1 (p.entrar d g).2 = some d

/-! ## El contrato se puede cumplir, y no por descuido -/

/-- La proyección que saca el grafo tal cual. Muestra que el contrato de exacta no es
    imposible. No dice nada sobre proyectar a texto: eso es de cada proyección concreta. -/
def Proyeccion.identidad : Proyeccion Grafo :=
  { conserva := id, salir := id, leer := id, entrar := fun t _ => t, perdida := fun _ => 0 }

theorem Proyeccion.identidad_exacta : Proyeccion.identidad.Exacta :=
  ⟨{ se_recupera := fun _ => rfl
     entra_lo_leido := fun _ _ => rfl
     ida_y_vuelta := fun _ => rfl
     mide := fun _ => ⟨fun _ => rfl, fun _ => rfl⟩ }, fun _ => rfl⟩

/-- Una proyección que tira todo no es exacta: no puede recuperar un grafo que no sea el
    que ella misma inventa al leer. Es el contraejemplo del concilio, ahora rechazado. -/
theorem tirar_todo_no_es_exacta (p : Proyeccion Unit) (g g' : Grafo) (hd : g ≠ g') :
    ¬ p.Exacta := by
  intro h
  exact hd (exacta_distingue p h g g' rfl)

/-!
## Abierto

- La arbitrariedad del paso: "un mismo grafo se dice con muchos textos y un texto admite más
  de un grafo". Aquí `salir` y `leer` son funciones, o sea una regla ya elegida. Que haya
  muchas reglas posibles es que haya muchas `Proyeccion`; no hay teorema sobre eso.
- "Se lo recupera entero o por secciones" y "se cambia el nodo y se proyecta de nuevo a su
  archivo, sin tocar el resto": depende de cómo se reconoce una parte al volver a entrar
  (`Nivel2_Edicion.lean`, "Abierto").
- Que el código se pueda proyectar de vuelta, y que código y documentos entren con las mismas
  reglas (`docs/spec/principios/criterios.md`, principio 2): es de Árboles.
-/

end SldbSpec
