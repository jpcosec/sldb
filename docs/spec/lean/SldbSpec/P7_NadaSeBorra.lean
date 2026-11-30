/-
  Principio 7, primera parte: adentro no se borra, y lo calculado se rehace.

  "Adentro no se borra lo que alguien declaró ni lo que se observó: lo que deja de sostenerse
  queda dicho. Lo que el sistema calcula a partir de eso es otra cosa: no tiene autoridad y se
  puede rehacer." (`docs/spec/principios/fundamentos.md`, principio 7)

  estructuras.md, tabla de "Hecho": observado y declarado no se pueden quitar; propuesto y
  calculado sí.
-/
import SldbSpec.Pasos

namespace SldbSpec

theorem firme_no_calculado (h : Hecho) (hf : h.firme = true) :
    (h.como != .calculado) = true := by
  cases hc : h.como <;> simp_all [Hecho.firme]

theorem firme_no_propuesto (h : Hecho) (hf : h.firme = true) : h.como ≠ .propuesto := by
  intro hc; simp [Hecho.firme, hc] at hf

/-- Ningún paso quita un hecho observado o declarado. Vale para todas las operaciones:
    retirar, descartar una propuesta, limpiar lo calculado, rehacerlo, y las demás. -/
theorem paso_firmes (g : Grafo) (op : Op) (h : Hecho) (hm : h ∈ g.hechos)
    (hf : h.firme = true) : h ∈ (g.paso op).hechos := by
  have hnc := firme_no_calculado h hf
  have hnp := firme_no_propuesto h hf
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with e | e <;> rw [e]
    · exact hm
    · simp [Grafo.aplicar, hm]
  | descartar x =>
    simp only [Grafo.paso]
    split
    · rename_i hc
      refine List.mem_filter.mpr ⟨hm, ?_⟩
      simp
      intro e
      exact hnp (e ▸ hc.2)
    · exact hm
  | limpiarCalculados =>
    simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter, hm, hnc]
  | recalcular c =>
    simp [Grafo.paso, Grafo.noCalculados, List.mem_filter, hm, hnc]

/-- Tampoco una secuencia de pasos, por larga que sea. -/
theorem pasos_firmes (g : Grafo) (ops : List Op) (h : Hecho) (hm : h ∈ g.hechos)
    (hf : h.firme = true) : h ∈ (g.pasos ops).hechos := by
  induction ops generalizing g with
  | nil => exact hm
  | cons op ops ih => exact ih _ (paso_firmes g op h hm hf)

/-- Las operaciones que suman no quitan ningún hecho, firme o no. -/
theorem suma_hechos (g : Grafo) (o : OpSuma) (h : Hecho) (hm : h ∈ g.hechos) :
    h ∈ (g.paso (.suma o)).hechos := by
  rcases suma_nada_o_aplica g o with e | e <;> rw [e]
  · exact hm
  · simp [Grafo.aplicar, hm]

/-- Retirar no quita nada: agrega un hecho declarado que dice "retirado", y el sujeto queda
    retirado a la vista de cualquier consulta. -/
theorem retirar_se_ve (g : Grafo) (au : Autor) (s : Sujeto) (hs : g.existe s)
    (hau : au.esCalculo = false) :
    let g' := g.paso (.suma (.retirar au s))
    g'.nodos = g.nodos ∧ g'.relaciones = g.relaciones ∧ g'.retirado s := by
  refine ⟨?_, ?_, ?_⟩
  · simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hs, hau]
  · simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hs, hau]
  · exact ⟨⟨s, au, .declarado, g.reloj, .retirado⟩,
      by simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hs, hau], rfl, rfl, rfl⟩

/-- Lo retirado sigue retirado: ningún paso lo deshace.

    DECISIÓN PENDIENTE (concilio, etapa 1): el spec no dice si retirar es definitivo. Aquí lo
    es, porque sale de que lo declarado no se quita. -/
theorem retirado_permanece (g : Grafo) (op : Op) (s : Sujeto) (h : g.retirado s) :
    (g.paso op).retirado s := by
  obtain ⟨f, hf, r1, r2, r3⟩ := h
  exact ⟨f, paso_firmes g op f hf (by simp [Hecho.firme, r3]), r1, r2, r3⟩

/-! ## Lo calculado no tiene autoridad y se puede rehacer -/

/-- Limpiar lo calculado deja intacto todo lo demás: observado, declarado y propuesto. -/
theorem limpiar_conserva (g : Grafo) :
    (g.paso .limpiarCalculados).noCalculados = g.noCalculados ∧
    (g.paso .limpiarCalculados).nodos = g.nodos ∧
    (g.paso .limpiarCalculados).relaciones = g.relaciones ∧
    (g.paso .limpiarCalculados).anclas = g.anclas := by
  simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.filter_filter]

/-- Rehacer lo calculado deja intacto todo lo demás. -/
theorem recalcular_conserva (g : Grafo) (c : Calculo) :
    (g.paso (.recalcular c)).noCalculados = g.noCalculados := by
  have h1 : (c.derivar g.limpio).filter (fun h => h.como != .calculado) = [] := by
    apply List.filter_eq_nil_iff.mpr
    intro h hh
    simp [c.solo_calculados _ h hh]
  have h2 : g.noCalculados.filter (fun h => h.como != .calculado) = g.noCalculados := by
    simp [Grafo.noCalculados, List.filter_filter]
  show ((c.derivar g.limpio ++ g.noCalculados).filter _) = g.noCalculados
  rw [List.filter_append, h1, h2, List.nil_append]

/-- Rehacer lo calculado no toca nodos, relaciones ni anclas. -/
theorem recalcular_conserva_resto (g : Grafo) (c : Calculo) :
    (g.paso (.recalcular c)).nodos = g.nodos ∧
    (g.paso (.recalcular c)).relaciones = g.relaciones ∧
    (g.paso (.recalcular c)).anclas = g.anclas :=
  ⟨rfl, rfl, rfl⟩

/-- Lo que se deriva no depende de lo que ya estaba calculado. -/
theorem derivar_de_limpio (g g' : Grafo) (c : Calculo) (hn : g.nodos = g'.nodos)
    (hr : g.relaciones = g'.relaciones) (ha : g.anclas = g'.anclas)
    (hh : g.noCalculados = g'.noCalculados) : c.derivar g.limpio = c.derivar g'.limpio := by
  apply c.no_mira_calculados
  · exact hn
  · exact hr
  · exact ha
  · simp [Grafo.limpio, Grafo.noCalculados, List.filter_filter] at hh ⊢
    exact hh

/-- Rehacer dos veces da los mismos hechos que rehacer una. -/
theorem recalcular_idempotente (g : Grafo) (c : Calculo) :
    ((g.paso (.recalcular c)).paso (.recalcular c)).hechos = (g.paso (.recalcular c)).hechos := by
  have hc := recalcular_conserva g c
  have hd : c.derivar (g.paso (.recalcular c)).limpio = c.derivar g.limpio :=
    derivar_de_limpio _ _ c rfl rfl rfl hc
  show c.derivar (g.paso (.recalcular c)).limpio ++ (g.paso (.recalcular c)).noCalculados
      = c.derivar g.limpio ++ g.noCalculados
  rw [hd, hc]

/-- Borrar todo lo calculado y rehacerlo da los mismos hechos que rehacerlo directamente. -/
theorem limpiar_y_recalcular (g : Grafo) (c : Calculo) :
    ((g.paso .limpiarCalculados).paso (.recalcular c)).hechos
      = (g.paso (.recalcular c)).hechos := by
  have hl := limpiar_conserva g
  have hd : c.derivar (g.paso .limpiarCalculados).limpio = c.derivar g.limpio :=
    derivar_de_limpio _ _ c hl.2.1 hl.2.2.1 hl.2.2.2 hl.1
  show c.derivar (g.paso .limpiarCalculados).limpio ++ (g.paso .limpiarCalculados).noCalculados
      = c.derivar g.limpio ++ g.noCalculados
  rw [hd, hl.1]

end SldbSpec
