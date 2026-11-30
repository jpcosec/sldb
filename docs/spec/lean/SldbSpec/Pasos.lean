/-
  Lo que vale para todo paso.

  Estos lemas son la base de los archivos `P1` a `P8`: cada uno dice algo que ninguna
  operación rompe. Se prueban una vez sobre `Grafo.paso`, que recorre todas las operaciones.
-/
import SldbSpec.Operaciones

namespace SldbSpec

/-! ## Un paso que suma: o no hace nada, o aplica su delta -/

theorem suma_nada_o_aplica (g : Grafo) (o : OpSuma) :
    g.paso (.suma o) = g ∨ g.paso (.suma o) = g.aplicar (o.delta g) := by
  simp only [Grafo.paso]
  split
  · exact Or.inl rfl
  · exact Or.inr rfl

/-- Una operación que no cumple su condición deja el grafo exactamente como estaba: mismo
    reloj, misma identidad libre. -/
theorem sin_delta_no_cambia (g : Grafo) (o : OpSuma) (h : (o.delta g).hechos = []) :
    g.paso (.suma o) = g := by
  simp [Grafo.paso, h]

/-! ## Qué agrega una operación -/

/-- Un delta correcto para un grafo: lo nuevo usa la identidad libre y el instante actual, y
    habla de cosas que existen o que el mismo delta crea. -/
structure Delta.Ok (g : Grafo) (d : Delta) : Prop where
  nodos : ∀ i ∈ d.nodos, i = g.siguiente
  nodos_nodup : d.nodos.Nodup
  rels : ∀ r ∈ d.relaciones, r.ident = g.siguiente ∧ r.origen ∈ g.nodos ∧
    r.destino ∈ g.nodos ∧ r.tipo ∈ g.nodos
  rels_nodup : (d.relaciones.map (·.ident)).Nodup
  anclas : ∀ a ∈ d.anclas, (a.nodo ∈ g.nodos ∨ a.nodo ∈ d.nodos) ∧ a.cuando = g.reloj
  hechos : ∀ h ∈ d.hechos, h.cuando = g.reloj ∧
    (g.existe h.sujeto ∨ (∃ i ∈ d.nodos, h.sujeto = .nodo i) ∨
      (∃ r ∈ d.relaciones, h.sujeto = .relacion r.ident))

theorem Delta.nada_ok (g : Grafo) : Delta.nada.Ok g := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp [Delta.nada]

theorem delta_ok (g : Grafo) (b : g.Bien) (o : OpSuma) : (o.delta g).Ok g := by
  cases o with
  | crearNodo au =>
    simp only [OpSuma.delta]
    split
    · exact Delta.nada_ok g
    · refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp
  | anclar au donde contenido huella regla =>
    simp only [OpSuma.delta]
    split
    · exact Delta.nada_ok g
    · refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp
  | relacionar au tipo origen destino =>
    simp only [OpSuma.delta]
    split
    · rename_i hc
      refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp
      exact ⟨hc.2.2.1, hc.2.2.2, hc.2.1⟩
    · exact Delta.nada_ok g
  | decir au s propuesto t =>
    simp only [OpSuma.delta]
    split
    · rename_i hc
      refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp
      exact hc.1
    · exact Delta.nada_ok g
  | retirar au s =>
    simp only [OpSuma.delta]
    split
    · rename_i hc
      refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp
      exact hc.1
    · exact Delta.nada_ok g
  | notarCambio au n huella =>
    simp only [OpSuma.delta]
    split
    · exact Delta.nada_ok g
    · split
      · rename_i hc
        refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp
        exact hc.1
      · exact Delta.nada_ok g
  | reanclar au n donde contenido huella regla motivo =>
    simp only [OpSuma.delta]
    split
    · rename_i hc
      refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp
      · exact hc.1
      · exact hc.1
    · exact Delta.nada_ok g
  | aceptar au h =>
    simp only [OpSuma.delta]
    split
    · rename_i hc
      refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp
      exact b.hechos_de_algo h hc.1
    · exact Delta.nada_ok g
  | actuar regla s t =>
    simp only [OpSuma.delta]
    split
    · exact Delta.nada_ok g
    · split
      · rename_i hc
        refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp
        exact hc.1
      · exact Delta.nada_ok g

/-! ## Existir no se pierde -/

theorem existe_mono (g g' : Grafo) (s : Sujeto)
    (hn : ∀ i ∈ g.nodos, i ∈ g'.nodos) (hr : ∀ r ∈ g.relaciones, r ∈ g'.relaciones)
    (h : g.existe s) : g'.existe s := by
  cases s with
  | nodo i => exact hn i h
  | relacion i => obtain ⟨r, hr', e⟩ := h; exact ⟨r, hr r hr', e⟩

/-! ## Todo paso conserva un grafo bien formado -/

theorem aplicar_bien (g : Grafo) (b : g.Bien) (d : Delta) (ok : d.Ok g) :
    (g.aplicar d).Bien := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro i hi
    simp [Grafo.aplicar] at hi ⊢
    rcases hi with hi | hi
    · rw [ok.nodos i hi]; exact Nat.lt_succ_self _
    · exact Nat.lt_succ_of_lt (b.nodos_usados i hi)
  · intro r hr
    simp [Grafo.aplicar] at hr ⊢
    rcases hr with hr | hr
    · rw [(ok.rels r hr).1]; exact Nat.lt_succ_self _
    · exact Nat.lt_succ_of_lt (b.rels_usadas r hr)
  · intro r hr
    simp [Grafo.aplicar] at hr ⊢
    rcases hr with hr | hr
    · have ⟨_, a, c, e⟩ := ok.rels r hr
      exact ⟨Or.inr a, Or.inr c, Or.inr e⟩
    · have ⟨a, c, e⟩ := b.extremos r hr
      exact ⟨Or.inr a, Or.inr c, Or.inr e⟩
  · intro a ha
    simp [Grafo.aplicar] at ha ⊢
    rcases ha with ha | ha
    · rcases (ok.anclas a ha).1 with h | h
      · exact Or.inr h
      · exact Or.inl h
    · exact Or.inr (b.anclas_en_nodos a ha)
  · intro h hh
    have mono : ∀ s, g.existe s → (g.aplicar d).existe s := fun s =>
      existe_mono g _ s (by intro i hi; simp [Grafo.aplicar, hi])
        (by intro r hr; simp [Grafo.aplicar, hr])
    simp [Grafo.aplicar] at hh
    rcases hh with hh | hh
    · rcases (ok.hechos h hh).2 with e | ⟨i, hi, e⟩ | ⟨r, hr, e⟩
      · exact mono _ e
      · rw [e]; simp [Grafo.existe, Grafo.aplicar, hi]
      · rw [e]; exact ⟨r, by simp [Grafo.aplicar, hr], rfl⟩
    · exact mono _ (b.hechos_de_algo h hh)
  · intro h hh hnc
    simp [Grafo.aplicar] at hh ⊢
    rcases hh with hh | hh
    · rw [(ok.hechos h hh).1]; exact Nat.lt_succ_self _
    · exact Nat.lt_succ_of_lt (b.hechos_antes h hh hnc)
  · intro a ha
    simp [Grafo.aplicar] at ha ⊢
    rcases ha with ha | ha
    · rw [(ok.anclas a ha).2]; exact Nat.lt_succ_self _
    · exact Nat.lt_succ_of_lt (b.anclas_antes a ha)
  · show (d.nodos ++ g.nodos).Nodup
    refine List.nodup_append.mpr ⟨ok.nodos_nodup, b.nodos_unicos, ?_⟩
    intro x hx y hy e
    rw [ok.nodos x hx] at e
    have := b.nodos_usados y hy
    rw [← e] at this
    exact Nat.lt_irrefl _ this
  · show ((d.relaciones ++ g.relaciones).map (·.ident)).Nodup
    rw [List.map_append]
    refine List.nodup_append.mpr ⟨ok.rels_nodup, b.rels_unicas, ?_⟩
    intro x hx y hy e
    simp at hx hy
    obtain ⟨r, hr, rfl⟩ := hx
    obtain ⟨r', hr', rfl⟩ := hy
    have h1 := (ok.rels r hr).1
    have h2 := b.rels_usadas r' hr'
    rw [← e, h1] at h2
    exact Nat.lt_irrefl _ h2

theorem paso_bien (g : Grafo) (b : g.Bien) (op : Op) : (g.paso op).Bien := by
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with h | h
    · rw [h]; exact b
    · rw [h]; exact aplicar_bien g b _ (delta_ok g b o)
  | descartar h =>
    simp only [Grafo.paso]
    split
    · refine ⟨b.nodos_usados, b.rels_usadas, b.extremos, b.anclas_en_nodos, ?_, ?_, ?_,
        b.nodos_unicos, b.rels_unicas⟩
      · intro x hx
        simp [List.mem_filter] at hx
        exact b.hechos_de_algo x hx.1
      · intro x hx hnc
        simp [List.mem_filter] at hx ⊢
        exact Nat.lt_succ_of_lt (b.hechos_antes x hx.1 hnc)
      · intro a ha
        exact Nat.lt_succ_of_lt (b.anclas_antes a ha)
    · exact b
  | limpiarCalculados =>
    refine ⟨b.nodos_usados, b.rels_usadas, b.extremos, b.anclas_en_nodos, ?_, ?_, ?_,
      b.nodos_unicos, b.rels_unicas⟩
    · intro x hx
      simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter] at hx
      exact b.hechos_de_algo x hx.1
    · intro x hx hnc
      simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter] at hx ⊢
      exact Nat.lt_succ_of_lt (b.hechos_antes x hx.1 hnc)
    · intro a ha
      exact Nat.lt_succ_of_lt (b.anclas_antes a ha)
  | recalcular c =>
    refine ⟨b.nodos_usados, b.rels_usadas, b.extremos, b.anclas_en_nodos, ?_, ?_, ?_,
      b.nodos_unicos, b.rels_unicas⟩
    · intro x hx
      simp [Grafo.paso, Grafo.noCalculados, List.mem_filter] at hx
      rcases hx with hx | hx
      · exact existe_mono g.limpio _ _ (fun i hi => hi) (fun r hr => hr) (c.de_algo _ x hx)
      · exact b.hechos_de_algo x hx.1
    · intro x hx hnc
      simp [Grafo.paso, Grafo.noCalculados, List.mem_filter] at hx ⊢
      rcases hx with hx | hx
      · exact absurd (c.solo_calculados _ x hx) hnc
      · exact Nat.lt_succ_of_lt (b.hechos_antes x hx.1 hnc)
    · intro a ha
      exact Nat.lt_succ_of_lt (b.anclas_antes a ha)

theorem vacio_bien : Grafo.vacio.Bien := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp [Grafo.vacio]

/-- Todo grafo al que se llega desde el vacío está bien formado. -/
theorem pasos_bien (g : Grafo) (b : g.Bien) (ops : List Op) : (g.pasos ops).Bien := by
  induction ops generalizing g with
  | nil => exact b
  | cons op ops ih => exact ih _ (paso_bien g b op)

end SldbSpec
