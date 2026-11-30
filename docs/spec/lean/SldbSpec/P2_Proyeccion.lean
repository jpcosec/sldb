/-
  Principio 2: entre signo y símbolo no hay un paso natural, lo fijan reglas.

  "Cada proyección dice con qué reglas se hace, y por eso se puede comprobar volviendo."
  (`docs/spec/principios/fundamentos.md`, principio 2)

  estructuras.md, "Proyección": toda proyección dice con qué reglas se hace, qué conserva y
  cómo se comprueba. "Hay una proyección que cada documento trae: la de la estructura con que
  entró. Esa es exacta."

  Aquí no hay modelo de referencia de un texto: el paso entre texto y grafo es arbitrario, y
  eso es justo lo que dice el principio. Lo que se fija es el contrato que toda proyección
  cumple. Al final hay un caso trivial que muestra que el contrato se puede cumplir.
-/
import SldbSpec.Basico

namespace SldbSpec

/-- Una proyección hacia textos de tipo `T`. `salir` no devuelve un grafo: proyectar no
    cambia la red. -/
structure Proyeccion (T : Type) where
  /-- Con qué reglas se hace. -/
  reglas : String
  /-- Qué conserva del grafo: la parte que la proyección promete no perder. -/
  conserva : Grafo → Grafo
  /-- Sacar lo de adentro. -/
  salir : Grafo → T
  /-- Volver a entrar un texto, sobre el grafo que había. -/
  entrar : T → Grafo → Grafo

/-- Lo que toda proyección cumple, pierda o no. -/
structure Proyeccion.Comprobable {T : Type} (p : Proyeccion T) : Prop where
  /-- Salir y volver a entrar sin tocar nada deja el grafo como estaba: mismos nodos, con
      las mismas identidades. -/
  ida_y_vuelta : ∀ g, p.entrar (p.salir g) g = g
  /-- Lo que sale depende solo de lo que la proyección dice conservar. -/
  solo_lo_conservado : ∀ g g', p.conserva g = p.conserva g' → p.salir g = p.salir g'

/-- Una proyección exacta: no pierde nada, y lo que se escribe es lo que vuelve a salir. -/
structure Proyeccion.Exacta {T : Type} (p : Proyeccion T) : Prop extends p.Comprobable where
  /-- No pierde nada. -/
  conserva_todo : ∀ g, p.conserva g = g
  /-- Si se entra un texto, al salir se obtiene ese mismo texto. -/
  vuelta_e_ida : ∀ t g, p.salir (p.entrar t g) = t

/-- Una proyección con pérdida lo dice: hay grafos distintos que dan el mismo texto, y la
    diferencia está fuera de lo que conserva. -/
def Proyeccion.Pierde {T : Type} (p : Proyeccion T) : Prop :=
  ∃ g g', g.hechos ≠ g'.hechos ∧ p.conserva g = p.conserva g'

/-! ## La proyección por la estructura original -/

/-- Entrar un documento entero y sacarlo por la estructura con que entró.
    `entrar` devuelve el grafo y el nodo raíz del documento. -/
structure ProyeccionOriginal (D : Type) where
  entrar : D → Grafo → Grafo × Ident
  salir : Grafo → Ident → Option D

/-- "Esa devuelve el documento tal como estaba" (README, "Entrar y volver a salir").

    ABIERTO: el spec no dice qué tan exacto es "como estaba". Aquí es igualdad en `D`. Si `D`
    son los bytes del archivo, es byte a byte; si `D` es el texto normalizado, es salvo
    espacios. La decisión es elegir `D`. -/
def ProyeccionOriginal.Devuelve {D : Type} (p : ProyeccionOriginal D) : Prop :=
  ∀ d g, p.salir (p.entrar d g).1 (p.entrar d g).2 = some d

/-! ## El contrato se puede cumplir -/

/-- La proyección que saca el grafo tal cual. -/
def Proyeccion.identidad : Proyeccion Grafo :=
  { reglas := "el grafo mismo", conserva := id, salir := id, entrar := fun t _ => t }

theorem Proyeccion.identidad_exacta : Proyeccion.identidad.Exacta :=
  { ida_y_vuelta := fun _ => rfl
    solo_lo_conservado := fun _ _ h => h
    conserva_todo := fun _ => rfl
    vuelta_e_ida := fun _ _ => rfl }

end SldbSpec
