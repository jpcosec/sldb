/-
  Principio 8: se consulta, no se contempla.

  "Nadie ve la red entera. Se le pregunta. Una respuesta dice hasta dónde miró, y distingue
  'no hay' de 'no se miró'. Preguntar no cambia la red."
  (`docs/spec/principios/fundamentos.md`, principio 8)
-/
import SldbSpec.Basico

namespace SldbSpec

/-- Hasta dónde miró una consulta. -/
inductive Alcance where
  | todo                       -- miró todo lo que la pregunta pedía
  | parte (falto : String)     -- miró una parte, y dice qué faltó
  | nada (porque : String)     -- no pudo mirar, y dice por qué
  deriving DecidableEq, Repr

/-- Una respuesta: lo que encontró y hasta dónde miró. No se puede construir una respuesta
    sin decir el alcance. -/
structure Respuesta (α : Type) where
  hallado : List α
  alcance : Alcance
  deriving Repr

/-- "No hay": miró todo y no encontró. -/
def Respuesta.noHay {α : Type} (r : Respuesta α) : Prop :=
  r.hallado = [] ∧ r.alcance = .todo

/-- "No se miró": no pudo mirar. -/
def Respuesta.noSeMiro {α : Type} (r : Respuesta α) : Prop :=
  ∃ p, r.alcance = .nada p

/-- Las dos respuestas vacías no se confunden. -/
theorem noHay_no_es_noSeMiro {α : Type} (r : Respuesta α) : ¬ (r.noHay ∧ r.noSeMiro) := by
  intro ⟨⟨_, h1⟩, ⟨p, h2⟩⟩
  rw [h1] at h2
  cases h2

/-- Una consulta es una función del grafo a una respuesta. Preguntar no cambia la red: el
    tipo no devuelve un grafo. Un eje es esto mismo: una consulta que entrega nodos
    (estructuras.md, "Eje"). -/
abbrev Consulta (α : Type) := Grafo → Respuesta α

abbrev Eje := Consulta Ident

/-- El cruce de dos ejes: lo que está en los dos. Mira tanto como el que menos miró. -/
def Eje.cruce (a b : Eje) : Eje := fun g =>
  let ra := a g
  let rb := b g
  { hallado := ra.hallado.filter (fun i => rb.hallado.contains i)
    alcance := match ra.alcance, rb.alcance with
      | .todo, x => x
      | x, _ => x }

/-- El cruce no inventa: todo lo que entrega está en los dos ejes. -/
theorem cruce_en_los_dos (a b : Eje) (g : Grafo) (i : Ident)
    (h : i ∈ (Eje.cruce a b g).hallado) : i ∈ (a g).hallado ∧ i ∈ (b g).hallado := by
  simp [Eje.cruce, List.mem_filter] at h
  exact h

/-- El cruce solo dice que miró todo si los dos miraron todo. -/
theorem cruce_alcance (a b : Eje) (g : Grafo) (h : (Eje.cruce a b g).alcance = .todo) :
    (a g).alcance = .todo ∧ (b g).alcance = .todo := by
  simp only [Eje.cruce] at h
  cases ha : (a g).alcance <;> cases hb : (b g).alcance <;> simp_all

/-! ## Ante dos candidatos no se elige en silencio -/

/-- Resolver una referencia: ninguno, uno, o varios. -/
inductive Resolucion where
  | ninguno
  | uno (i : Ident)
  | varios (candidatos : List Ident)
  deriving DecidableEq, Repr

def resolver : List Ident → Resolucion
  | [] => .ninguno
  | [i] => .uno i
  | cs => .varios cs

/-- Con dos o más candidatos nunca se devuelve uno solo
    (`docs/spec/principios/criterios.md`, principio 8: "elegir en silencio entre dos funciones
    que calzan con el nombre citado"). -/
theorem resolver_no_elige (cs : List Ident) (h : 2 ≤ cs.length) :
    resolver cs = .varios cs := by
  match cs, h with
  | _ :: _ :: _, _ => rfl

end SldbSpec
