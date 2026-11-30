/-
  Lo que vale para todo paso.

  Estos lemas son la base de los archivos `P1` a `P8`: cada uno dice algo que ninguna
  operación rompe. Se prueban una vez sobre `Grafo.paso`, que recorre todas las operaciones.
-/
import SldbSpec.Operaciones
import SldbSpec.Modulos.Hallazgos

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
  hechos : ∀ h ∈ d.hechos, h.cuando = g.reloj ∧
    (g.existe h.sujeto ∨ (∃ i ∈ d.nodos, h.sujeto = .nodo i) ∨
      (∃ r ∈ d.relaciones, h.sujeto = .relacion r.ident))

theorem Delta.nada_ok (g : Grafo) : Delta.nada.Ok g := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> simp [Delta.nada]

theorem delta_ok (g : Grafo) (hd : ∀ h ∈ g.hechos, g.existe h.sujeto) (o : OpSuma) :
    (o.delta g).Ok g := by
  cases o with
  | crearNodo au =>
    simp only [OpSuma.delta]
    split
    · exact Delta.nada_ok g
    · refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> simp
  | relacionar au tipo origen destino =>
    simp only [OpSuma.delta]
    split
    · rename_i hc
      refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> simp
      exact ⟨hc.2.2.1, hc.2.2.2, hc.2.1⟩
    · exact Delta.nada_ok g
  | decir au s propuesto t =>
    simp only [OpSuma.delta]
    split
    · rename_i hc
      refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> simp
      exact hc.1
    · exact Delta.nada_ok g
  | retirar au s =>
    simp only [OpSuma.delta]
    split
    · rename_i hc
      refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> simp
      exact hc.1
    · exact Delta.nada_ok g
  | anotar au s observado c =>
    simp only [OpSuma.delta]
    split
    · rename_i hc
      refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> simp
      exact hc.1
    · exact Delta.nada_ok g
  | aceptar au h =>
    simp only [OpSuma.delta]
    split
    · rename_i hc
      refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> simp
      exact hd h hc.1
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
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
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
    · rw [h]; exact aplicar_bien g b _ (delta_ok g b.hechos_de_algo o)
  | descartar h =>
    simp only [Grafo.paso]
    split
    · refine ⟨b.nodos_usados, b.rels_usadas, b.extremos, ?_, ?_,
        b.nodos_unicos, b.rels_unicas⟩
      · intro x hx
        simp [List.mem_filter] at hx
        exact b.hechos_de_algo x hx.1
      · intro x hx hnc
        simp [List.mem_filter] at hx ⊢
        exact Nat.lt_succ_of_lt (b.hechos_antes x hx.1 hnc)
    · exact b
  | limpiarCalculados =>
    refine ⟨b.nodos_usados, b.rels_usadas, b.extremos, ?_, ?_,
      b.nodos_unicos, b.rels_unicas⟩
    · intro x hx
      simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter] at hx
      exact b.hechos_de_algo x hx.1
    · intro x hx hnc
      simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter] at hx ⊢
      exact Nat.lt_succ_of_lt (b.hechos_antes x hx.1 hnc)
  | recalcular c =>
    refine ⟨b.nodos_usados, b.rels_usadas, b.extremos, ?_, ?_,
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

theorem vacio_bien : Grafo.vacio.Bien := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> simp [Grafo.vacio]

/-- Todo grafo al que se llega desde el vacío está bien formado. -/
theorem pasos_bien (g : Grafo) (b : g.Bien) (ops : List Op) : (g.pasos ops).Bien := by
  induction ops generalizing g with
  | nil => exact b
  | cons op ops ih => exact ih _ (paso_bien g b op)

/-- En una lista de relaciones sin identidades repetidas, una identidad nombra una sola. -/
theorem una_por_identidad : ∀ (l : List Relacion), (l.map (·.ident)).Nodup →
    ∀ r ∈ l, ∀ r' ∈ l, r.ident = r'.ident → r = r'
  | [], _, r, hr, _, _, _ => by cases hr
  | x :: xs, hu, r, hr, r', hr', e => by
    simp only [List.map_cons, List.nodup_cons, List.mem_map, not_exists, not_and] at hu
    rcases List.mem_cons.mp hr with h1 | h1 <;> rcases List.mem_cons.mp hr' with h2 | h2
    · rw [h1, h2]
    · subst h1; exact absurd e.symm (hu.1 r' h2)
    · subst h2; exact absurd e (hu.1 r h1)
    · exact una_por_identidad xs hu.2 r h1 r' h2 e

/-- Un grafo bien formado tiene la estructura bien: es la parte de `Bien` que vale salvo
    renombrar. -/
theorem Grafo.Bien.estructura {g : Grafo} (b : g.Bien) : g.Estructura :=
  ⟨b.extremos, b.hechos_de_algo, una_por_identidad _ b.rels_unicas⟩

/-! ## La estructura se conserva con cualquier identidad libre

Lo de arriba usa los contadores del modelo. Un motor toma la identidad y el instante de sus
puertos, y no son consecutivos. Lo que sigue no pide que las identidades usadas sean menores
que la siguiente: pide solo que la siguiente no esté usada. -/

/-- La identidad `i` no está usada y el instante `t` es posterior a todo hecho que no es
    calculado. -/
structure Grafo.Libre (g : Grafo) (i : Ident) (t : Nat) : Prop where
  nodo : i ∉ g.nodos
  relacion : ∀ r ∈ g.relaciones, r.ident ≠ i
  instante : ∀ h ∈ g.hechos, h.como ≠ .calculado → h.cuando < t

/-- El mismo grafo, con otros contadores. -/
def Grafo.con (g : Grafo) (i : Ident) (t : Nat) : Grafo := { g with siguiente := i, reloj := t }

/-- En un grafo bien formado, sus propios contadores están libres. -/
theorem Grafo.Bien.libre {g : Grafo} (b : g.Bien) : g.Libre g.siguiente g.reloj :=
  ⟨fun h => Nat.lt_irrefl _ (b.nodos_usados _ h),
   fun r hr e => Nat.lt_irrefl _ (e ▸ b.rels_usadas r hr),
   b.hechos_antes⟩

theorem Grafo.Estructura.con {g : Grafo} (e : g.Estructura) (i : Ident) (t : Nat) :
    (g.con i t).Estructura := ⟨e.extremos, e.hechos_de_algo, e.rels_una⟩

/-- Todo paso conserva la estructura, si la identidad siguiente está libre. -/
theorem paso_estructura (g : Grafo) (e : g.Estructura) (hl : g.Libre g.siguiente g.reloj)
    (op : Op) : (g.paso op).Estructura := by
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with h | h
    · rw [h]; exact e
    · rw [h]
      have ok := delta_ok g e.hechos_de_algo o
      generalize o.delta g = d at ok
      refine ⟨?_, ?_, ?_⟩
      · intro r hr
        simp [Grafo.aplicar] at hr ⊢
        rcases hr with hr | hr
        · have ⟨_, a, c, x⟩ := ok.rels r hr
          exact ⟨Or.inr a, Or.inr c, Or.inr x⟩
        · have ⟨a, c, x⟩ := e.extremos r hr
          exact ⟨Or.inr a, Or.inr c, Or.inr x⟩
      · intro x hx
        have mono : ∀ s, g.existe s → (g.aplicar d).existe s := fun s =>
          existe_mono g _ s (by intro i hi; simp [Grafo.aplicar, hi])
            (by intro r hr; simp [Grafo.aplicar, hr])
        simp [Grafo.aplicar] at hx
        rcases hx with hx | hx
        · rcases (ok.hechos x hx).2 with y | ⟨i, hi, y⟩ | ⟨r, hr, y⟩
          · exact mono _ y
          · rw [y]; simp [Grafo.existe, Grafo.aplicar, hi]
          · rw [y]; exact ⟨r, by simp [Grafo.aplicar, hr], rfl⟩
        · exact mono _ (e.hechos_de_algo x hx)
      · intro r hr r' hr' ei
        simp only [Grafo.aplicar, List.mem_append] at hr hr'
        rcases hr with hr | hr <;> rcases hr' with hr' | hr'
        · exact una_por_identidad _ ok.rels_nodup r hr r' hr' ei
        · exact absurd (ei ▸ (ok.rels r hr).1) (hl.relacion r' hr')
        · exact absurd (ei ▸ (ok.rels r' hr').1) (hl.relacion r hr)
        · exact e.rels_una r hr r' hr' ei
  | descartar h =>
    simp only [Grafo.paso]
    split
    · refine ⟨e.extremos, ?_, e.rels_una⟩
      intro x hx
      simp [List.mem_filter] at hx
      exact e.hechos_de_algo x hx.1
    · exact e
  | limpiarCalculados =>
    refine ⟨e.extremos, ?_, e.rels_una⟩
    intro x hx
    simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter] at hx
    exact e.hechos_de_algo x hx.1
  | recalcular c =>
    refine ⟨e.extremos, ?_, e.rels_una⟩
    intro x hx
    simp [Grafo.paso, Grafo.noCalculados, List.mem_filter] at hx
    rcases hx with hx | hx
    · exact existe_mono g.limpio _ _ (fun i hi => hi) (fun r hr => hr) (c.de_algo _ x hx)
    · exact e.hechos_de_algo x hx.1

/-- La identidad que crea una operación, si crea una: la de un nodo o la de una relación. -/
def Grafo.creado (g : Grafo) : Op → Option Ident
  | .suma o =>
    if (o.delta g).nodos = [] ∧ (o.delta g).relaciones = [] then none else some g.siguiente
  | _ => none

/-- Un nodo que aparece en un paso lleva la identidad que estaba libre. -/
theorem paso_nodos_de (g : Grafo) (op : Op) (j : Ident) (hj : j ∈ (g.paso op).nodos) :
    j ∈ g.nodos ∨ j = g.siguiente := by
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with h | h <;> rw [h] at hj
    · exact Or.inl hj
    · simp only [Grafo.aplicar, List.mem_append] at hj
      rcases hj with hj | hj
      · right
        cases o <;> simp only [OpSuma.delta] at hj <;> (repeat' split at hj) <;>
          simp [Delta.nada] at hj <;> exact hj
      · exact Or.inl hj
  | descartar h => simp only [Grafo.paso] at hj; split at hj <;> exact Or.inl hj
  | limpiarCalculados => exact Or.inl hj
  | recalcular c => exact Or.inl hj

/-! ## Cómo termina una operación

Toda operación de Grafo termina de una de las tres maneras del vocabulario base
(`Modulos/Hallazgos.lean`): se hizo, no hacía falta, o no se hizo con un aviso que dice por
qué. El aviso va sin clase: la clase la pone quien expone la operación. -/

/-- Qué pide cada operación que suma para hacerse. Es el texto del aviso cuando no se hace. -/
def OpSuma.condicion : OpSuma → String
  | .crearNodo _ => "crear un nodo: el autor no puede ser un cálculo"
  | .relacionar _ _ _ _ =>
    "relacionar: el autor no puede ser un cálculo, y el tipo, el origen y el destino tienen que existir"
  | .decir _ _ _ _ => "decir: el sujeto tiene que existir, y un cálculo solo puede proponer"
  | .anotar _ _ _ _ =>
    "anotar: el sujeto tiene que existir, y un cálculo solo puede anotar una observación"
  | .retirar _ _ => "retirar: el sujeto tiene que existir y el autor no puede ser un cálculo"
  | .aceptar _ _ =>
    "aceptar: tiene que ser una propuesta del grafo y el autor no puede ser un cálculo"

/-- El reporte de una operación de Grafo. -/
def Grafo.reporte (g : Grafo) : Op → Reporte
  | .suma o =>
    if (o.delta g).hechos = [] then
      .noSeHizo (Aviso.de "grafo.condicion" "operación" ("no se hizo. " ++ o.condicion) .adentro)
    else .hecho
  | .descartar h =>
    if h ∈ g.hechos ∧ h.como = .propuesto then .hecho
    else .noSeHizo (Aviso.de "grafo.condicion" "operación"
      "no se hizo. descartar: tiene que ser una propuesta del grafo" .adentro)
  | .limpiarCalculados => if g.noCalculados = g.hechos then .noHaciaFalta else .hecho
  | .recalcular _ => .hecho

/-- Todo reporte de Grafo está bien hecho: ningún "no se hizo" va sin su aviso. -/
theorem Grafo.reporte_bien (g : Grafo) (op : Op) : (g.reporte op).Bien := by
  cases op with
  | suma o =>
    simp only [Grafo.reporte]
    split
    · exact Reporte.noSeHizo_bien _ (texto_lleno _ _ (by decide))
    · exact Reporte.hecho_bien
  | descartar h =>
    simp only [Grafo.reporte]
    split
    · exact Reporte.hecho_bien
    · exact Reporte.noSeHizo_bien _ (by decide)
  | limpiarCalculados =>
    simp only [Grafo.reporte]
    split
    · exact Reporte.noHaciaFalta_bien
    · exact Reporte.hecho_bien
  | recalcular c => exact Reporte.hecho_bien

/-- Si no se hizo, el grafo queda exactamente igual. -/
theorem noSeHizo_no_cambia (g : Grafo) (op : Op) (h : (g.reporte op).resultado = .noSeHizo) :
    g.paso op = g := by
  cases op with
  | suma o =>
    simp only [Grafo.reporte] at h
    split at h
    · rename_i hv; simp [Grafo.paso, hv]
    · cases h
  | descartar x =>
    simp only [Grafo.reporte] at h
    split at h
    · cases h
    · rename_i hv; simp [Grafo.paso, hv]
  | limpiarCalculados => simp only [Grafo.reporte] at h; split at h <;> cases h
  | recalcular c => cases h

/-- Si no hacía falta, los nodos, las relaciones y los hechos quedan iguales. -/
theorem noHaciaFalta_no_cambia (g : Grafo) (op : Op)
    (h : (g.reporte op).resultado = .noHaciaFalta) :
    (g.paso op).nodos = g.nodos ∧ (g.paso op).relaciones = g.relaciones ∧
    (g.paso op).hechos = g.hechos := by
  cases op with
  | suma o => simp only [Grafo.reporte] at h; split at h <;> cases h
  | descartar x => simp only [Grafo.reporte] at h; split at h <;> cases h
  | limpiarCalculados =>
    simp only [Grafo.reporte] at h
    split at h
    · rename_i hv; exact ⟨rfl, rfl, hv⟩
    · cases h
  | recalcular c => cases h

end SldbSpec
