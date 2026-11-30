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
theorem paso_nodo_nuevo (g : Grafo) (b : g.Bien) (op : Op) (i : Ident)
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
  rcases paso_nodo_nuevo g b op i hnuevo with h | h
  · exact absurd h hno
  · rw [h]; exact b.nodos_usados j hj

/-- En todo grafo construido desde el vacío no hay dos nodos con la misma identidad. -/
theorem desde_vacio_unicos (ops : List Op) : (Grafo.vacio.pasos ops).nodos.Nodup :=
  (pasos_bien _ vacio_bien ops).nodos_unicos

/-! ## Anclar crea un nodo y nada más -/

/-- Lo que hace anclar, cuando lo pide una persona o un agente: un nodo, su ancla, lo que se
    vio y quién lo marcó. Ninguna relación. JP, 2026-11-27: "un anclaje crea solo un nodo". -/
theorem anclar_un_nodo (g : Grafo) (au : Autor) (donde contenido : String) (hu : Nat)
    (regla : String) (hau : au.esCalculo = false) :
    let g' := g.paso (.suma (.anclar au donde contenido hu regla))
    g'.nodos = g.siguiente :: g.nodos ∧
    g'.relaciones = g.relaciones ∧
    g'.anclaVigente g.siguiente = some ⟨g.siguiente, donde, contenido, hu, regla, g.reloj⟩ := by
  simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hau, Grafo.anclaVigente]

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

/-! ## El afuera perturba pero no instruye -/

/-- Notar un cambio afuera no toca nodos, relaciones ni anclas. A lo más agrega un hecho
    observado. Qué se sigue de eso lo decide la red (`P7_Sosten.lean`), no el archivo. -/
theorem notarCambio_solo_observa (g : Grafo) (au : Autor) (n : Ident) (hu : Option Nat) :
    let g' := g.paso (.suma (.notarCambio au n hu))
    g'.nodos = g.nodos ∧ g'.relaciones = g.relaciones ∧ g'.anclas = g.anclas ∧
    (g'.hechos = g.hechos ∨
      g'.hechos = ⟨.nodo n, au, .observado, g.reloj, .cambio hu⟩ :: g.hechos) := by
  rcases suma_nada_o_aplica g (.notarCambio au n hu) with h | h
  · simp [h]
  · simp only [h, Grafo.aplicar, OpSuma.delta]
    split
    · simp [Delta.nada]
    · split <;> simp [Delta.nada]

/-- El sensor no inventa: si la huella que trae es la misma que el ancla vio, no pasa nada.
    El grafo queda exactamente igual. -/
theorem misma_huella_no_es_cambio (g : Grafo) (au : Autor) (n : Ident) (an : Ancla)
    (hv : g.anclaVigente n = some an) :
    g.paso (.suma (.notarCambio au n (some an.huella))) = g := by
  apply sin_delta_no_cambia
  simp [OpSuma.delta, hv, Delta.nada]

/-- Un nodo sin ancla no siente nada: "sldb siente del afuera solo lo que tiene sensor". El
    grafo queda exactamente igual. -/
theorem sin_ancla_no_siente (g : Grafo) (au : Autor) (n : Ident) (hu : Option Nat)
    (hv : g.anclaVigente n = none) : g.paso (.suma (.notarCambio au n hu)) = g := by
  apply sin_delta_no_cambia
  simp [OpSuma.delta, hv, Delta.nada]

theorem delta_anclas (g : Grafo) (o : OpSuma) :
    (o.delta g).anclas = [] ∨
    (∃ au d c h r, o = .anclar au d c h r) ∨
    (∃ au n d c h r m, o = .reanclar au n d c h r m) := by
  cases o with
  | anclar au d c h r => exact Or.inr (Or.inl ⟨au, d, c, h, r, rfl⟩)
  | reanclar au n d c h r m => exact Or.inr (Or.inr ⟨au, n, d, c, h, r, m, rfl⟩)
  | crearNodo au => left; simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | relacionar au t o d => left; simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | decir au s p t => left; simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | retirar au s => left; simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | notarCambio au n hu =>
    left; simp only [OpSuma.delta]
    split
    · simp [Delta.nada]
    · split <;> simp [Delta.nada]
  | aceptar au h => left; simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | actuar regla s t =>
    left; simp only [OpSuma.delta]
    split
    · simp [Delta.nada]
    · split <;> simp [Delta.nada]

/-- No hay reconexión sola. Las anclas solo cambian al anclar o al anclar de nuevo; ningún
    otro paso las toca (JP, 2026-11-27: "la reconexión es consecuencia de un anclaje nuevo,
    no es algo que se busque activamente"). -/
theorem anclas_solo_por_anclaje (g : Grafo) (op : Op) :
    (g.paso op).anclas = g.anclas ∨
    (∃ au d c h r, op = .suma (.anclar au d c h r)) ∨
    (∃ au n d c h r m, op = .suma (.reanclar au n d c h r m)) := by
  cases op with
  | suma o =>
    rcases delta_anclas g o with h | ⟨au, d, c, hh, r, rfl⟩ | ⟨au, n, d, c, hh, r, m, rfl⟩
    · left
      rcases suma_nada_o_aplica g o with e | e <;> rw [e]
      simp [Grafo.aplicar, h]
    · exact Or.inr (Or.inl ⟨au, d, c, hh, r, rfl⟩)
    · exact Or.inr (Or.inr ⟨au, n, d, c, hh, r, m, rfl⟩)
  | descartar h => left; simp only [Grafo.paso]; split <;> rfl
  | limpiarCalculados => exact Or.inl rfl
  | recalcular c => exact Or.inl rfl

/-- Ningún paso quita un ancla: un nodo tiene anclas sucesivas en el tiempo, y las anteriores
    quedan (estructuras.md, "Ancla"). -/
theorem paso_anclas (g : Grafo) (op : Op) (a : Ancla) (ha : a ∈ g.anclas) :
    a ∈ (g.paso op).anclas := by
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with h | h <;> rw [h]
    · exact ha
    · simp [Grafo.aplicar, ha]
  | descartar h => simp only [Grafo.paso]; split <;> exact ha
  | limpiarCalculados => exact ha
  | recalcular c => exact ha

/-! ## No hay observación sin sensor -/

/-- Todo hecho observado habla de un nodo que tiene un ancla. "Lo que sldb sabe del afuera lo
    sabe por sensores." -/
def Grafo.observadoConAncla (g : Grafo) : Prop :=
  ∀ h ∈ g.hechos, h.como = .observado → ∃ a ∈ g.anclas, h.sujeto = .nodo a.nodo

theorem delta_observado (g : Grafo) (o : OpSuma) :
    ∀ h ∈ (o.delta g).hechos, h.como = .observado →
      ∃ a ∈ (o.delta g).anclas ++ g.anclas, h.sujeto = .nodo a.nodo := by
  cases o with
  | crearNodo au => simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | anclar au d c hu r => simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | relacionar au t ori d => simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | decir au s p t =>
    simp only [OpSuma.delta]; split
    · cases p <;> simp
    · simp [Delta.nada]
  | retirar au s => simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | notarCambio au n hu =>
    simp only [OpSuma.delta]
    split
    · simp [Delta.nada]
    · rename_i an hv
      split
      · intro h hh _
        simp at hh; subst hh
        have hm : an ∈ g.anclas := List.mem_of_find?_eq_some hv
        have hp := List.find?_some hv
        simp at hp
        exact ⟨an, by simp [hm], by simp [hp]⟩
      · simp [Delta.nada]
  | reanclar au n d c hu r m => simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | aceptar au h =>
    simp only [OpSuma.delta]; split
    · simp
    · simp [Delta.nada]
  | actuar regla s t =>
    simp only [OpSuma.delta]
    split
    · simp [Delta.nada]
    · split <;> simp [Delta.nada]

/-- Ningún paso deja una observación sin sensor. -/
theorem paso_observadoConAncla (g : Grafo) (op : Op) (ho : g.observadoConAncla) :
    (g.paso op).observadoConAncla := by
  intro h hh hc
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with e | e
    · rw [e] at hh ⊢; exact ho h hh hc
    · rw [e] at hh ⊢
      simp only [Grafo.aplicar] at hh ⊢
      rcases List.mem_append.mp hh with hh | hh
      · exact delta_observado g o h hh hc
      · obtain ⟨a, ha, e'⟩ := ho h hh hc
        exact ⟨a, List.mem_append_right _ ha, e'⟩
  | descartar x =>
    simp only [Grafo.paso] at hh ⊢
    split at hh
    · rename_i hg
      simp only [hg, and_self, ite_true]
      simp [List.mem_filter] at hh
      exact ho h hh.1 hc
    · rename_i hg
      simp only [hg, ite_false]
      exact ho h hh hc
  | limpiarCalculados =>
    simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter] at hh
    exact ho h hh.1 hc
  | recalcular c =>
    simp [Grafo.paso, Grafo.noCalculados, List.mem_filter] at hh
    rcases hh with hh | hh
    · have := c.solo_calculados _ h hh; rw [this] at hc; cases hc
    · exact ho h hh.1 hc

/-- En todo grafo construido desde el vacío, cada observación tiene su sensor. -/
theorem desde_vacio_observadoConAncla (ops : List Op) :
    (Grafo.vacio.pasos ops).observadoConAncla := by
  suffices h : ∀ g : Grafo, g.observadoConAncla → (g.pasos ops).observadoConAncla from
    h _ (by intro x hx; simp [Grafo.vacio] at hx)
  induction ops with
  | nil => intro g h; exact h
  | cons op ops ih => intro g h; exact ih _ (paso_observadoConAncla g op h)

/-- Anclar de nuevo no crea un nodo: es el mismo, con un ancla más, y queda declarado por
    quién y por qué. -/
theorem reanclar_mismo_nodo (g : Grafo) (au : Autor) (n : Ident) (donde contenido : String)
    (hu : Nat) (regla motivo : String) (hn : n ∈ g.nodos) (hau : au.esCalculo = false) :
    let g' := g.paso (.suma (.reanclar au n donde contenido hu regla motivo))
    g'.nodos = g.nodos ∧
    g'.anclaVigente n = some ⟨n, donde, contenido, hu, regla, g.reloj⟩ ∧
    (⟨.nodo n, au, .declarado, g.reloj, .reanclado motivo⟩ : Hecho) ∈ g'.hechos := by
  simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hn, hau, Grafo.anclaVigente]

end SldbSpec
