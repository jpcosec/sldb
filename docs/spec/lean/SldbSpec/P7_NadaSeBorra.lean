/-
  Principio 7, primera parte: adentro no se borra, y lo calculado se rehace.

  "Adentro no se borra lo que alguien declaró ni lo que se observó: lo que deja de sostenerse
  queda dicho. Lo que el sistema calcula a partir de eso es otra cosa: no tiene autoridad y se
  puede rehacer." (`docs/spec/principios/fundamentos.md`, principio 7)

  estructuras.md, tabla de "Hecho": observado y declarado no se pueden quitar; propuesto y
  calculado sí.
-/
import SldbSpec.Operaciones

namespace SldbSpec

/-- Un hecho firme del grafo: está, y es observado o declarado. -/
def Grafo.tieneFirme (g : Grafo) (h : Hecho) : Prop :=
  h ∈ g.hechos ∧ h.firme = true

private theorem firme_no_calculado (h : Hecho) (hf : h.firme = true) :
    (h.como != .calculado) = true := by
  cases hc : h.como <;> simp_all [Hecho.firme]

private theorem firme_no_propuesto (h : Hecho) (hf : h.firme = true) :
    h.como ≠ .propuesto := by
  intro hc; simp [Hecho.firme, hc] at hf

/-- Ninguna operación quita un hecho observado o declarado. Incluye retirar, descartar una
    propuesta, limpiar lo calculado y rehacerlo. -/
theorem firmes_permanecen (g : Grafo) (au : Autor) (d : String) (hu : Nat) (r : String)
    (t : Nat) (h' : Hecho) (s : Sujeto) (c : Calculo) (ti o de n : Ident) (h : Hecho)
    (hf : g.tieneFirme h) :
    (g.crearNodo).1.tieneFirme h ∧
    (g.anclar au d hu r t).1.tieneFirme h ∧
    (g.relacionar ti o de).1.tieneFirme h ∧
    (g.decir h').tieneFirme h ∧
    (g.retirar s au t).tieneFirme h ∧
    (g.notarCambio n au hu t).tieneFirme h ∧
    (g.reanclar n au d hu r t).tieneFirme h ∧
    (g.aceptar h' au t).tieneFirme h ∧
    (g.descartar h').tieneFirme h ∧
    g.limpiarCalculados.tieneFirme h ∧
    (g.recalcular c).tieneFirme h := by
  obtain ⟨hm, hfi⟩ := hf
  have hnc := firme_no_calculado h hfi
  have hnp := firme_no_propuesto h hfi
  refine ⟨⟨?_, hfi⟩, ⟨?_, hfi⟩, ⟨?_, hfi⟩, ⟨?_, hfi⟩, ⟨?_, hfi⟩, ⟨?_, hfi⟩, ⟨?_, hfi⟩,
    ⟨?_, hfi⟩, ⟨?_, hfi⟩, ⟨?_, hfi⟩, ⟨?_, hfi⟩⟩
  all_goals
    simp [Grafo.crearNodo, Grafo.anclar, Grafo.relacionar, Grafo.decir, Grafo.retirar,
      Grafo.notarCambio, Grafo.reanclar, Grafo.aceptar, Grafo.descartar,
      Grafo.limpiarCalculados, Grafo.recalcular, Grafo.noCalculados, List.mem_filter,
      hm, hnc, hnp]

/-- Retirar no quita el nodo ni sus hechos: agrega un hecho declarado que dice "retirado". -/
theorem retirar_es_decir (g : Grafo) (s : Sujeto) (au : Autor) (t : Nat) :
    (g.retirar s au t).nodos = g.nodos ∧
    (g.retirar s au t).relaciones = g.relaciones ∧
    ∃ h, (g.retirar s au t).hechos = h :: g.hechos ∧ h.dice = .retirado ∧
      h.como = .declarado ∧ h.autor = au := by
  simp [Grafo.retirar, Grafo.decir]

/-- Un sujeto está retirado si hay un hecho declarado que lo dice. Es algo que una consulta
    puede ver: el nodo sigue ahí. -/
def Grafo.retirado (g : Grafo) (s : Sujeto) : Prop :=
  ∃ h ∈ g.hechos, h.sujeto = s ∧ h.dice = .retirado ∧ h.como = .declarado

theorem retirar_se_ve (g : Grafo) (s : Sujeto) (au : Autor) (t : Nat) :
    (g.retirar s au t).retirado s := by
  refine ⟨{ sujeto := s, autor := au, como := .declarado, cuando := t, dice := .retirado },
    ?_, rfl, rfl, rfl⟩
  simp [Grafo.retirar, Grafo.decir]

/-! ## Lo calculado no tiene autoridad y se puede rehacer -/

/-- Limpiar lo calculado deja intacto todo lo demás: observado, declarado y propuesto. -/
theorem limpiar_conserva_no_calculados (g : Grafo) :
    g.limpiarCalculados.noCalculados = g.noCalculados := by
  simp [Grafo.limpiarCalculados, Grafo.noCalculados, List.filter_filter]

/-- Rehacer lo calculado deja intacto todo lo demás. -/
theorem recalcular_conserva_no_calculados (g : Grafo) (c : Calculo) :
    (g.recalcular c).noCalculados = g.noCalculados := by
  have h1 : (c.derivar g.noCalculados).filter (fun h => h.como != .calculado) = [] := by
    apply List.filter_eq_nil_iff.mpr
    intro h hh
    simp [c.solo_calculados _ h hh]
  have h2 : g.noCalculados.filter (fun h => h.como != .calculado) = g.noCalculados := by
    simp [Grafo.noCalculados, List.filter_filter]
  show ((c.derivar g.noCalculados ++ g.noCalculados).filter _) = g.noCalculados
  rw [List.filter_append, h1, h2, List.nil_append]

/-- Rehacer dos veces da lo mismo que rehacer una: lo calculado depende solo de lo que no es
    calculado. -/
theorem recalcular_idempotente (g : Grafo) (c : Calculo) :
    ((g.recalcular c).recalcular c).hechos = (g.recalcular c).hechos := by
  have h := recalcular_conserva_no_calculados g c
  show c.derivar (g.recalcular c).noCalculados ++ (g.recalcular c).noCalculados
      = c.derivar g.noCalculados ++ g.noCalculados
  rw [h]

/-- Borrar todo lo calculado y rehacerlo da lo mismo que rehacerlo directamente. -/
theorem limpiar_y_recalcular (g : Grafo) (c : Calculo) :
    (g.limpiarCalculados.recalcular c).hechos = (g.recalcular c).hechos := by
  have h := limpiar_conserva_no_calculados g
  show c.derivar g.limpiarCalculados.noCalculados ++ g.limpiarCalculados.noCalculados
      = c.derivar g.noCalculados ++ g.noCalculados
  rw [h]

end SldbSpec
