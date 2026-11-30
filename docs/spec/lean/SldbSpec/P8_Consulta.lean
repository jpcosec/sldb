/-
  Principio 8: se consulta, no se contempla.

  "Nadie ve la red entera. Se le pregunta. Una respuesta dice hasta dónde miró, y distingue
  'no hay' de 'no se miró'. Preguntar no cambia la red."
  (`docs/spec/principios/fundamentos.md`, principio 8)

  README, "Lo que resulta": "una respuesta no puede esconder lo que no sabe".

  "Preguntar no cambia la red" aquí es por tipo: una consulta no devuelve un grafo. Eso no
  prueba nada sobre un motor real. Para una implementación es un contrato que se comprueba
  comparando el grafo antes y después (etapa 2, módulo Consulta).
-/
import SldbSpec.Basico

namespace SldbSpec

/-- Hasta dónde miró una consulta. -/
inductive Alcance where
  | todo                              -- miró todo lo que la pregunta pedía
  | parte (falto : List String)       -- miró una parte, y dice qué faltó
  | nada (porque : List String)       -- no pudo mirar, y dice por qué
  deriving DecidableEq, Repr

/-- Una respuesta: lo que encontró y hasta dónde miró. No se puede construir una respuesta
    sin decir el alcance. -/
structure Respuesta (α : Type) where
  hallado : List α
  alcance : Alcance
  deriving Repr

/-- Una consulta es una función del grafo a una respuesta. Un eje es esto mismo: una consulta
    que entrega nodos (estructuras.md, "Eje"). -/
abbrev Consulta (α : Type) := Grafo → Respuesta α

abbrev Eje := Consulta Ident

/-- Una consulta honesta respecto de lo que pregunta (`cumple`): no inventa, y si dice que
    miró todo, no se le escapó nada. Es lo que impide responder "nada cambió" sin haber
    tenido con qué comparar (`docs/spec/principios/criterios.md`, principio 8).

    Esto no impide ser evasivo: una consulta que responde siempre "no pude mirar" es honesta.
    Cuándo una consulta está obligada a mirar depende de qué tiene a mano el motor (un índice
    construido, una fuente legible), y eso es del contrato del módulo Consulta, no del modelo
    (concilio, segunda vuelta). -/
structure Consulta.Honesta {α : Type} (q : Consulta α) (cumple : Grafo → α → Prop) : Prop where
  no_inventa : ∀ g x, x ∈ (q g).hallado → cumple g x
  todo_es_todo : ∀ g, (q g).alcance = .todo → ∀ x, cumple g x → x ∈ (q g).hallado
  nada_es_nada : ∀ g p, (q g).alcance = .nada p → (q g).hallado = []

/-- En una consulta honesta, una respuesta vacía que dice haber mirado todo significa que no
    hay nada. -/
theorem vacio_y_todo_es_no_hay {α : Type} (q : Consulta α) (cumple : Grafo → α → Prop)
    (h : q.Honesta cumple) (g : Grafo) (hv : (q g).hallado = []) (ht : (q g).alcance = .todo) :
    ∀ x, ¬ cumple g x := by
  intro x hx
  have := h.todo_es_todo g ht x hx
  rw [hv] at this
  cases this

/-! ## El cruce de ejes -/

/-- Juntar dos alcances: lo que faltó en cualquiera de los dos falta en el cruce, y no
    depende del orden en que se pregunte. -/
def Alcance.junta : Alcance → Alcance → Alcance
  | .todo, .todo => .todo
  | .nada p, .nada q => .nada (p ++ q)
  | .nada p, .parte q => .nada (p ++ q)
  | .parte p, .nada q => .nada (p ++ q)
  | .nada p, .todo => .nada p
  | .todo, .nada q => .nada q
  | .parte p, .parte q => .parte (p ++ q)
  | .parte p, .todo => .parte p
  | .todo, .parte q => .parte q

/-- El cruce de dos ejes: lo que está en los dos. Si alguno no pudo mirar, el cruce no
    entrega nada. -/
def Eje.cruce (a b : Eje) : Eje := fun g =>
  let ra := a g
  let rb := b g
  let al := ra.alcance.junta rb.alcance
  { hallado := match al with
      | .nada _ => []
      | _ => ra.hallado.filter (fun i => rb.hallado.contains i)
    alcance := al }

/-- El cruce dice que miró todo solo si los dos miraron todo. -/
theorem junta_todo (x y : Alcance) : x.junta y = .todo ↔ x = .todo ∧ y = .todo := by
  cases x <;> cases y <;> simp [Alcance.junta]

/-- Si alguno de los dos no pudo mirar, el cruce no pudo mirar, en cualquier orden. -/
theorem junta_nada (x y : Alcance) (h : (∃ p, x = .nada p) ∨ (∃ p, y = .nada p)) :
    ∃ p, x.junta y = .nada p := by
  rcases h with ⟨p, rfl⟩ | ⟨p, rfl⟩
  · cases y <;> exact ⟨_, rfl⟩
  · cases x <;> exact ⟨_, rfl⟩

/-- La clase de alcance que resulta no depende del orden en que se pregunte. Las causas son
    las mismas, en otro orden: como listas no son iguales, y por eso el teorema habla de la
    clase y no de la igualdad. -/
theorem junta_no_depende_del_orden (x y : Alcance) :
    (x.junta y = .todo ↔ y.junta x = .todo) ∧
    ((∃ p, x.junta y = .nada p) ↔ (∃ p, y.junta x = .nada p)) ∧
    ((∃ p, x.junta y = .parte p) ↔ (∃ p, y.junta x = .parte p)) := by
  cases x <;> cases y <;> simp [Alcance.junta]

/-- El cruce de dos ejes honestos es honesto respecto de cumplir las dos cosas. -/
theorem cruce_honesto (a b : Eje) (ca cb : Grafo → Ident → Prop) (ha : a.Honesta ca)
    (hb : b.Honesta cb) : (Eje.cruce a b).Honesta (fun g i => ca g i ∧ cb g i) := by
  refine ⟨?_, ?_, ?_⟩
  · intro g x hx
    simp only [Eje.cruce] at hx
    split at hx
    · cases hx
    · simp [List.mem_filter] at hx
      exact ⟨ha.no_inventa g x hx.1, hb.no_inventa g x hx.2⟩
  · intro g ht x hx
    simp only [Eje.cruce] at ht ⊢
    have ⟨h1, h2⟩ := (junta_todo _ _).mp ht
    rw [ht]
    simp [List.mem_filter]
    exact ⟨ha.todo_es_todo g h1 x hx.1, hb.todo_es_todo g h2 x hx.2⟩
  · intro g p hp
    simp only [Eje.cruce] at hp ⊢
    rw [hp]

/-! ## Ante dos candidatos no se elige en silencio -/

/-- Resolver una referencia: ninguno, uno, o varios. -/
inductive Resolucion where
  | ninguno
  | uno (i : Ident)
  | varios (candidatos : List Ident)
  deriving DecidableEq, Repr

def resolver (candidatos : List Ident) : Resolucion :=
  match candidatos.eraseDups with
  | [] => .ninguno
  | [i] => .uno i
  | cs => .varios cs

/-- Si resolver entrega uno solo, es que no había otro candidato distinto
    (`docs/spec/principios/criterios.md`, principio 8: rechaza "elegir en silencio entre dos
    funciones que calzan con el nombre citado"). -/
theorem resolver_uno (cs : List Ident) (i : Ident) (h : resolver cs = .uno i) :
    cs.eraseDups = [i] := by
  simp only [resolver] at h
  split at h
  · cases h
  · rename_i j hj; cases h; exact hj
  · cases h

end SldbSpec
