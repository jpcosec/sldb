/-
  Principio 1: el valor sale de las relaciones.

  "Un nodo no vale por sí mismo ni por su nombre; vale por los hechos en que entra. Que dos
  cosas sean la misma es también una relación, que alguien declara."
  (`docs/spec/principios/fundamentos.md`, principio 1)

  estructuras.md, "Store": "Dos nombres iguales en dos stores no son la misma cosa. Que dos
  nodos de stores distintos son la misma cosa es una relación declarada."
-/
import SldbSpec.Operaciones

namespace SldbSpec

/-- `a` y `b` son la misma cosa si hay una relación de ese tipo entre ellas. El tipo "es la
    misma que" es un nodo que el núcleo no nombra: aquí es un parámetro. -/
def Grafo.mismaQue (g : Grafo) (misma a b : Ident) : Prop :=
  ∃ r ∈ g.relaciones, r.tipo = misma ∧ r.origen = a ∧ r.destino = b

/-- Solo `relacionar` agrega relaciones. Crear nodos, anclar, decir hechos, notar cambios,
    retirar o rehacer cálculos dejan las relaciones como estaban. -/
theorem solo_relacionar_relaciona (g : Grafo) (au : Autor) (d : String) (hu : Nat)
    (r : String) (t : Nat) (h : Hecho) (s : Sujeto) (c : Calculo) (n : Ident) :
    (g.crearNodo).1.relaciones = g.relaciones ∧
    (g.anclar au d hu r t).1.relaciones = g.relaciones ∧
    (g.decir h).relaciones = g.relaciones ∧
    (g.retirar s au t).relaciones = g.relaciones ∧
    (g.notarCambio n au hu t).relaciones = g.relaciones ∧
    (g.reanclar n au d hu r t).relaciones = g.relaciones ∧
    (g.aceptar h au t).relaciones = g.relaciones ∧
    (g.descartar h).relaciones = g.relaciones ∧
    g.limpiarCalculados.relaciones = g.relaciones ∧
    (g.recalcular c).relaciones = g.relaciones := by
  simp [Grafo.crearNodo, Grafo.anclar, Grafo.decir, Grafo.retirar, Grafo.notarCambio,
    Grafo.reanclar, Grafo.aceptar, Grafo.descartar, Grafo.limpiarCalculados, Grafo.recalcular]

/-- Anclar dos veces lo mismo (mismo lugar, misma huella, misma regla) da dos nodos
    distintos, y no los declara la misma cosa. Juntarlos es un paso aparte, que alguien
    declara (README, "Entrar y volver a salir": anclar, juntar, sintetizar). -/
theorem anclar_igual_no_une (g : Grafo) (b : g.Bien) (au : Autor) (d : String) (hu : Nat)
    (r : String) (t : Nat) (misma : Ident) :
    let p1 := g.anclar au d hu r t
    let p2 := p1.1.anclar au d hu r t
    p1.2 ≠ p2.2 ∧ ¬ p2.1.mismaQue misma p1.2 p2.2 := by
  refine ⟨?_, ?_⟩
  · simp [Grafo.anclar]
  · intro ⟨x, hx, _, ho, _⟩
    simp [Grafo.anclar] at hx
    have hlt := (b.extremos x hx).1
    have := b.nodos_usados _ hlt
    simp [Grafo.anclar] at ho
    rw [ho] at this
    exact absurd this (Nat.lt_irrefl _)

/-! ## Un nombre vale dentro de su store -/

/-- La dirección de un nodo: en qué store está y cuál es. -/
structure Direccion where
  store : String
  nodo : Ident
  deriving DecidableEq, Repr

/-- Dos direcciones en stores distintos nunca son la misma, tengan el nodo que tengan. -/
theorem stores_distintos (a b : Direccion) (h : a.store ≠ b.store) : a ≠ b := by
  intro e; exact h (by rw [e])

end SldbSpec
