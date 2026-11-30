/-
  Principio 3: hay un adentro y un afuera, y el afuera perturba pero no instruye.

  "Adentro hay una red con topología propia, y solo ella tiene identidad."
  (`docs/spec/principios/fundamentos.md`, principio 3)

  estructuras.md, "Nodo": la identidad es "estable, única dentro de su store, nunca
  reutilizada. No depende de su contenido, de su nombre ni de dónde está algo afuera".
-/
import SldbSpec.Pasos

namespace SldbSpec

/-! ## Un nodo es ese nodo y lo sigue siendo -/

/-- Ningún paso quita un nodo. -/
theorem paso_nodos (g : Grafo) (op : Op) (i : Ident) (hi : i ∈ g.nodos) :
    i ∈ (g.paso op).nodos := by
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with h | h <;> rw [h]
    · exact hi
    · simp [Grafo.aplicar, hi]
  | descartar h => simp only [Grafo.paso]; split <;> exact hi
  | limpiarCalculados => exact hi
  | recalcular c => exact hi

theorem pasos_nodos (g : Grafo) (ops : List Op) (i : Ident) (hi : i ∈ g.nodos) :
    i ∈ (g.pasos ops).nodos := by
  induction ops generalizing g with
  | nil => exact hi
  | cons op ops ih => exact ih _ (paso_nodos g op i hi)

/-! ## La identidad no se reutiliza -/

/-- La identidad libre nunca retrocede. -/
theorem paso_siguiente (g : Grafo) (op : Op) : g.siguiente ≤ (g.paso op).siguiente := by
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with h | h <;> rw [h]
    · exact Nat.le_refl _
    · exact Nat.le_succ _
  | descartar h => simp only [Grafo.paso]; split <;> exact Nat.le_refl _
  | limpiarCalculados => exact Nat.le_refl _
  | recalcular c => exact Nat.le_refl _

/-- Un nodo que aparece en un paso lleva la identidad que estaba libre. -/
theorem paso_nodo_nuevo (g : Grafo) (b : ∀ h ∈ g.hechos, g.existe h.sujeto) (op : Op) (i : Ident)
    (hi : i ∈ (g.paso op).nodos) : i ∈ g.nodos ∨ i = g.siguiente := by
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with h | h <;> rw [h] at hi
    · exact Or.inl hi
    · simp [Grafo.aplicar] at hi
      rcases hi with hi | hi
      · exact Or.inr ((delta_ok g b o).nodos i hi)
      · exact Or.inl hi
  | descartar h => simp only [Grafo.paso] at hi; split at hi <;> exact Or.inl hi
  | limpiarCalculados => exact Or.inl hi
  | recalcular c => exact Or.inl hi

/-- Un nodo nuevo nunca toma la identidad de uno que ya estaba: su número es mayor que todos
    los anteriores. Junto con `paso_nodos` (nadie se va) y con que en un grafo bien formado no
    hay identidades repetidas (`Grafo.Bien.nodos_unicos`, que todo paso conserva), una
    identidad nombra siempre al mismo nodo y a uno solo.

    Vale porque el modelo no tiene la "limpieza aparte, posterior y pedida" que el README
    nombra para quitar nodos sin apoyo. Con ella, lo que seguiría protegiendo la identidad es
    `paso_siguiente`. Ver `README.md`, "Decisiones pendientes". -/
theorem identidad_no_se_reutiliza (g : Grafo) (b : g.Bien) (op : Op) (i : Ident)
    (hnuevo : i ∈ (g.paso op).nodos) (hno : i ∉ g.nodos) : ∀ j ∈ g.nodos, j < i := by
  intro j hj
  rcases paso_nodo_nuevo g b.hechos_de_algo op i hnuevo with h | h
  · exact absurd h hno
  · rw [h]; exact b.nodos_usados j hj

/-- En todo grafo construido desde el vacío no hay dos nodos con la misma identidad. -/
theorem desde_vacio_unicos (ops : List Op) : (Grafo.vacio.pasos ops).nodos.Nodup :=
  (pasos_bien _ vacio_bien ops).nodos_unicos

/-! ## Crear un nodo -/

/-- Crear un nodo, cuando lo pide una persona o un agente: hay un nodo más, con la identidad
    que estaba libre, y queda dicho quién lo creó. -/
theorem crearNodo_crea (g : Grafo) (au : Autor) (hau : au.esCalculo = false) :
    let g' := g.paso (.suma (.crearNodo au))
    g'.nodos = g.siguiente :: g.nodos ∧
    (⟨.nodo g.siguiente, au, .declarado, g.reloj, .existe⟩ : Hecho) ∈ g'.hechos ∧
    g.creado (.suma (.crearNodo au)) = some g.siguiente := by
  simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hau, Grafo.creado]

/-- Anotar un dato sobre algo que existe: queda un hecho más, observado o declarado, con la
    carga tal como llegó. No toca nodos ni relaciones. -/
theorem anotar_deja (g : Grafo) (au : Autor) (s : Sujeto) (ob : Bool) (c : Carga)
    (hs : g.existe s) (hau : ob = false → au.esCalculo = false) :
    let g' := g.paso (.suma (.anotar au s ob c))
    g'.nodos = g.nodos ∧ g'.relaciones = g.relaciones ∧
    g'.hechos = ⟨s, au, if ob then .observado else .declarado, g.reloj, .dato c⟩ :: g.hechos := by
  have hc : g.existe s ∧ (ob = false → au.esCalculo = false) := ⟨hs, hau⟩
  simp only [Grafo.paso, OpSuma.delta, ite_eq_left_of_eq_true _ _ (eq_true hc)]
  simp [Grafo.aplicar]

/-! ## Un paso crea a lo más un nodo -/

theorem delta_un_nodo (g : Grafo) (o : OpSuma) : (o.delta g).nodos.length ≤ 1 := by
  cases o <;> simp only [OpSuma.delta] <;> (repeat' split) <;> simp [Delta.nada]

/-- Ningún paso crea más de un nodo. -/
theorem paso_a_lo_mas_un_nodo (g : Grafo) (op : Op) :
    (g.paso op).nodos.length ≤ g.nodos.length + 1 := by
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with h | h <;> rw [h]
    · exact Nat.le_succ _
    · have := delta_un_nodo g o
      simp only [Grafo.aplicar, List.length_append]
      rw [Nat.add_comm]
      exact Nat.add_le_add_left this _
  | descartar h => simp only [Grafo.paso]; split <;> exact Nat.le_succ _
  | limpiarCalculados => exact Nat.le_succ _
  | recalcular c => exact Nat.le_succ _

/-!
Lo que este archivo tenía sobre anclas pasó a Anclaje (`Modulos/AnclajeModelo.lean`): anclar
crea un nodo y nada más, notar un cambio solo observa, sin ancla no se siente, no hay
reconexión sola, ningún paso quita un ancla, no hay observación sin sensor y anclar de nuevo
no crea un nodo.
-/

end SldbSpec
