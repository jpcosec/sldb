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
import SldbSpec.Modulos.Hallazgos

namespace SldbSpec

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
def Consulta.Honesta {α : Type} (q : Consulta α) (cumple : Grafo → α → Prop) : Prop :=
  ∀ g, (q g).Honesta (cumple g)

theorem Consulta.Honesta.de {α : Type} {q : Consulta α} {cumple : Grafo → α → Prop}
    (a : ∀ g x, x ∈ (q g).hallado → cumple g x)
    (b : ∀ g, (q g).alcance = .todo → ∀ x, cumple g x → x ∈ (q g).hallado)
    (c : ∀ g p, (q g).alcance = .nada p → (q g).hallado = []) : q.Honesta cumple :=
  fun g => ⟨a g, b g, c g⟩

theorem Consulta.Honesta.no_inventa {α : Type} {q : Consulta α} {cumple : Grafo → α → Prop}
    (h : q.Honesta cumple) : ∀ g x, x ∈ (q g).hallado → cumple g x := fun g => (h g).no_inventa

theorem Consulta.Honesta.todo_es_todo {α : Type} {q : Consulta α} {cumple : Grafo → α → Prop}
    (h : q.Honesta cumple) : ∀ g, (q g).alcance = .todo → ∀ x, cumple g x → x ∈ (q g).hallado :=
  fun g => (h g).todo_es_todo

theorem Consulta.Honesta.nada_es_nada {α : Type} {q : Consulta α} {cumple : Grafo → α → Prop}
    (h : q.Honesta cumple) : ∀ g p, (q g).alcance = .nada p → (q g).hallado = [] :=
  fun g => (h g).nada_es_nada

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

/-- El cruce de dos ejes honestos es honesto respecto de cumplir las dos cosas. -/
theorem cruce_honesto (a b : Eje) (ca cb : Grafo → Ident → Prop) (ha : a.Honesta ca)
    (hb : b.Honesta cb) : (Eje.cruce a b).Honesta (fun g i => ca g i ∧ cb g i) := by
  intro g
  refine ⟨?_, ?_, ?_⟩
  · intro x hx
    simp only [Eje.cruce] at hx
    split at hx
    · cases hx
    · simp [List.mem_filter] at hx
      exact ⟨ha.no_inventa g x hx.1, hb.no_inventa g x hx.2⟩
  · intro ht x hx
    simp only [Eje.cruce] at ht ⊢
    have ⟨h1, h2⟩ := (junta_todo _ _).mp ht
    rw [ht]
    simp [List.mem_filter]
    exact ⟨ha.todo_es_todo g h1 x hx.1, hb.todo_es_todo g h2 x hx.2⟩
  · intro p hp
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
