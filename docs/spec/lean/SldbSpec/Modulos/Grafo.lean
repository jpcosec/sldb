/-
  Contrato del módulo Grafo.

  `docs/spec/mecanismos/modulos.md`: "Guarda nodos, relaciones y hechos, con su identidad, su
  autor y su origen, dentro de un store. Es solo significado. Entrega: crear, leer, cambiar y
  declarar retirado. No conoce fuentes ni árboles. No pone nombres."

  El modelo es `Basico.lean` y `Operaciones.lean`: nodos, relaciones, hechos, identidad y
  reloj. No tiene anclas ni reglas. Lo que otro módulo guarda en un nodo es una carga que el
  grafo no lee.

  El contrato es de refinamiento, y vale salvo renombrar. Una implementación tiene su propio
  estado (`S`): una base de datos, archivos o lo que sea. Dice cómo se lee ese estado como un
  grafo del modelo (`ver`), cómo aplica una operación (`paso`) y qué identidad creó
  (`creado`). No tiene que usar las identidades 0, 1, 2…, ni el reloj del modelo, ni guardar
  listas en orden de inserción: los contadores `siguiente` y `reloj` de lo que `ver` entrega
  no se miran.

  Cumple si, para cada operación, hay una identidad libre y un instante libre tales que
  aplicarla en el modelo con esos dos da el mismo contenido que aplicarla en el motor y
  mirar (`Grafo.MismoContenido`, que es `Grafo.Equiv` sin renombrar: conjuntos, sin orden ni
  repeticiones). Dentro de un mismo motor no hace falta renombrar, porque la identidad y el
  instante nuevos son los que el motor eligió. Renombrar hace falta para comparar dos corridas
  distintas, la del motor y la del modelo desde el vacío: eso es `Grafo.Equiv` con `f` y `τ`.

  Con eso, lo que está probado sobre el modelo y se conserva por la equivalencia vale para la
  implementación sin probarlo de nuevo: la estructura, la autoría, que toda relación tiene
  quién la declaró, que no se quita un nodo ni un hecho firme, y que una identidad no se
  reutiliza.

  HALLAZGO: no está probado que la corrida entera del motor desde el vacío sea equivalente,
  salvo renombrar, a la corrida del modelo con sus contadores (lo que compara un test). Hace
  falta probar que el paso del modelo respeta `Grafo.Equiv`. Para eso faltan dos cosas en el
  spec: una ley en `Calculo` que diga que un cálculo no depende de los números de las
  identidades ni del orden de las listas, y que aceptar y descartar no nombren un hecho por su
  valor (decisión pendiente 19 de `README.md`).

  El reloj y las identidades son de Puertos. `ConPuertos` (al final) dice que la identidad y el
  instante de cada operación son los que entregan `PuertoIdentidades` y `PuertoReloj`. Con los
  contratos de esos dos puertos, una implementación atada a ellos cumple este contrato
  (`ConPuertos.cumple`). El modelo, con sus contadores, es el caso de los puertos de
  referencia.
-/
import SldbSpec.Pasos
import SldbSpec.P1_Relaciones
import SldbSpec.P3_Identidad
import SldbSpec.P6_Autoria
import SldbSpec.P7_NadaSeBorra
import SldbSpec.Equivalencia
import SldbSpec.Modulos.Puertos

namespace SldbSpec

/-- Un grafo bien formado. Es el estado de la implementación de referencia. -/
abbrev GrafoBien := { g : Grafo // g.Bien }

/-- Una implementación del módulo Grafo sobre un estado `S`. -/
structure ModuloGrafo (S : Type) where
  /-- El estado recién creado. -/
  vacio : S
  /-- Cómo se lee el estado como grafo del modelo. -/
  ver : S → Grafo
  /-- Aplicar una operación. -/
  paso : S → Op → S
  /-- La identidad que la operación crea, si crea una. Es lo que la operación entrega a quien
      la pidió: sin eso, quien crea un nodo no sabe cuál es. -/
  creado : S → Op → Option Ident
  /-- Cómo terminó la operación: se hizo, no hacía falta, o no se hizo con su aviso. -/
  reporte : S → Op → Reporte

namespace ModuloGrafo

variable {S : Type}

/-- El contrato. -/
structure Cumple (m : ModuloGrafo S) : Prop where
  /-- Un store nuevo no trae nada: ni nodos, ni relaciones, ni hechos. -/
  nace_vacio : (m.ver m.vacio).nodos = [] ∧ (m.ver m.vacio).relaciones = [] ∧
    (m.ver m.vacio).hechos = []
  /-- Aplicar y mirar da el mismo contenido que mirar y aplicar en el modelo, con alguna
      identidad libre y algún instante libre. Y la identidad que la operación dice haber
      creado es esa. -/
  fiel : ∀ s op, ∃ i t, (m.ver s).Libre i t ∧
    Grafo.MismoContenido (((m.ver s).con i t).paso op) (m.ver (m.paso s op)) ∧
    m.creado s op = ((m.ver s).con i t).creado op ∧
    m.reporte s op = ((m.ver s).con i t).reporte op

/-- El estado `s'` se ve como lo que deja `f` aplicada a lo que `s` se ve, con alguna
    identidad libre y algún instante libre, salvo el orden y las repeticiones. Así dicen los
    demás módulos qué dejan en el grafo sus operaciones, sin imponer los contadores del
    modelo. -/
def Deja (m : ModuloGrafo S) (s s' : S) (f : Grafo → Grafo) : Prop :=
  ∃ i t, (m.ver s).Libre i t ∧ Grafo.MismoContenido (f ((m.ver s).con i t)) (m.ver s')

/-- Una secuencia de operaciones. -/
def pasos (m : ModuloGrafo S) (s : S) : List Op → S
  | [] => s
  | op :: ops => m.pasos (m.paso s op) ops

/-! ## Lo que una implementación hereda del modelo -/

/-- Toda operación conserva la estructura. -/
theorem paso_estructura (m : ModuloGrafo S) (h : m.Cumple) (s : S) (op : Op)
    (e : (m.ver s).Estructura) : (m.ver (m.paso s op)).Estructura := by
  obtain ⟨i, t, hl, hm, _, _⟩ := h.fiel s op
  exact hm.estructura (SldbSpec.paso_estructura _ (e.con i t) ⟨hl.nodo, hl.relacion, hl.instante⟩ op)

/-- Toda operación conserva la autoría. -/
theorem paso_autoria (m : ModuloGrafo S) (h : m.Cumple) (s : S) (op : Op)
    (a : (m.ver s).autoriaBien) : (m.ver (m.paso s op)).autoriaBien := by
  obtain ⟨i, t, _, hm, _, _⟩ := h.fiel s op
  exact hm.autoria (SldbSpec.paso_autoria ((m.ver s).con i t) op a)

/-- Toda operación conserva que cada relación tiene quién la declaró. -/
theorem paso_relsDeclaradas (m : ModuloGrafo S) (h : m.Cumple) (s : S) (op : Op)
    (a : (m.ver s).relsDeclaradas) : (m.ver (m.paso s op)).relsDeclaradas := by
  obtain ⟨i, t, _, hm, _, _⟩ := h.fiel s op
  exact hm.relsDeclaradas (SldbSpec.paso_relsDeclaradas ((m.ver s).con i t) op a)

/-- Todo estado alcanzable se ve como un grafo con la estructura bien. -/
theorem alcanzable_estructura (m : ModuloGrafo S) (h : m.Cumple) (ops : List Op) :
    (m.ver (m.pasos m.vacio ops)).Estructura := by
  suffices x : ∀ s, (m.ver s).Estructura → (m.ver (m.pasos s ops)).Estructura from
    x _ (by
      obtain ⟨a, b, c⟩ := h.nace_vacio
      refine ⟨?_, ?_, ?_⟩ <;> simp [a, b, c])
  induction ops with
  | nil => intro s e; exact e
  | cons op ops ih => intro s e; exact ih _ (paso_estructura m h s op e)

/-- En ningún estado alcanzable hay una declaración firmada por un cálculo. -/
theorem alcanzable_autoria (m : ModuloGrafo S) (h : m.Cumple) (ops : List Op) :
    (m.ver (m.pasos m.vacio ops)).autoriaBien := by
  suffices x : ∀ s, (m.ver s).autoriaBien → (m.ver (m.pasos s ops)).autoriaBien from
    x _ (by intro f hf; rw [h.nace_vacio.2.2] at hf; cases hf)
  induction ops with
  | nil => intro s e; exact e
  | cons op ops ih => intro s e; exact ih _ (paso_autoria m h s op e)

/-- En ningún estado alcanzable hay una relación sin quien la declaró. -/
theorem alcanzable_relsDeclaradas (m : ModuloGrafo S) (h : m.Cumple) (ops : List Op) :
    (m.ver (m.pasos m.vacio ops)).relsDeclaradas := by
  suffices x : ∀ s, (m.ver s).relsDeclaradas → (m.ver (m.pasos s ops)).relsDeclaradas from
    x _ (by intro r hr; rw [h.nace_vacio.2.1] at hr; cases hr)
  induction ops with
  | nil => intro s e; exact e
  | cons op ops ih => intro s e; exact ih _ (paso_relsDeclaradas m h s op e)

/-- Ninguna operación de la implementación quita un nodo. -/
theorem no_quita_nodos (m : ModuloGrafo S) (h : m.Cumple) (s : S) (op : Op) (i : Ident)
    (hi : i ∈ (m.ver s).nodos) : i ∈ (m.ver (m.paso s op)).nodos := by
  obtain ⟨j, t, _, hm, _, _⟩ := h.fiel s op
  exact hm.nodos_ida i (paso_nodos ((m.ver s).con j t) op i hi)

/-- Ninguna operación de la implementación quita un hecho observado o declarado. -/
theorem no_quita_firmes (m : ModuloGrafo S) (h : m.Cumple) (s : S) (op : Op) (f : Hecho)
    (hm : f ∈ (m.ver s).hechos) (hf : f.firme = true) : f ∈ (m.ver (m.paso s op)).hechos := by
  obtain ⟨j, t, _, he, _, _⟩ := h.fiel s op
  obtain ⟨f', hf', c⟩ := he.hechos_ida f (paso_firmes ((m.ver s).con j t) op f hm hf)
  have hnc : f.como ≠ .calculado := by simpa using firme_no_calculado f hf
  rw [f.corresponde_id.unico c hnc]
  exact hf'

/-- Ninguna identidad se reutiliza: un nodo que aparece con una operación lleva la identidad
    que la operación dice haber creado, y esa identidad no estaba usada, ni por un nodo ni por
    una relación. -/
theorem nodo_nuevo_no_usado (m : ModuloGrafo S) (h : m.Cumple) (s : S) (op : Op)
    (e : (m.ver s).Estructura) (j : Ident) (hj : j ∈ (m.ver (m.paso s op)).nodos)
    (hno : j ∉ (m.ver s).nodos) : m.creado s op = some j ∧ ¬ (m.ver s).usa j := by
  obtain ⟨i, t, hl, he, hc, _⟩ := h.fiel s op
  obtain ⟨k, hk, rfl⟩ := he.nodos_vuelta j hj
  have hk' : k ∈ (((m.ver s).con i t).paso op).nodos := hk
  rcases paso_nodo_nuevo ((m.ver s).con i t) e.hechos_de_algo op k hk' with x | x
  · exact absurd x hno
  · have hi : k = i := x
    subst hi
    refine ⟨?_, ?_⟩
    · rw [hc]
      cases op with
      | suma o =>
        simp only [Grafo.creado]
        split
        · rename_i hv
          rcases suma_nada_o_aplica ((m.ver s).con k t) o with y | y
          · rw [y] at hk'; exact absurd hk' hno
          · rw [y] at hk'
            simp [Grafo.aplicar, hv.1] at hk'
            exact absurd hk' hno
        · rfl
      | descartar x => simp only [Grafo.paso] at hk'; split at hk' <;> exact absurd hk' hno
      | limpiarCalculados => exact absurd hk' hno
      | recalcular c => exact absurd hk' hno
    · rintro (y | ⟨r, hr, y⟩)
      · exact hl.nodo y
      · exact hl.relacion r hr y

/-- Toda operación reporta bien: ningún "no se hizo" va sin su aviso. -/
theorem reporta_bien (m : ModuloGrafo S) (h : m.Cumple) (s : S) (op : Op) :
    (m.reporte s op).Bien := by
  obtain ⟨i, t, _, _, _, hr⟩ := h.fiel s op
  rw [hr]; exact Grafo.reporte_bien _ op

/-- Una operación que no se hizo, o que no hacía falta, deja el mismo contenido. -/
theorem callado_no_cambia (m : ModuloGrafo S) (h : m.Cumple) (s : S) (op : Op)
    (hr : (m.reporte s op).resultado ≠ .seHizo) :
    Grafo.MismoContenido (m.ver s) (m.ver (m.paso s op)) := by
  obtain ⟨i, t, _, he, _, hrep⟩ := h.fiel s op
  rw [hrep] at hr
  have hr' := hr
  have hc : (((m.ver s).con i t).paso op).nodos = (m.ver s).nodos ∧
      (((m.ver s).con i t).paso op).relaciones = (m.ver s).relaciones ∧
      (((m.ver s).con i t).paso op).hechos = (m.ver s).hechos := by
    cases hx : (((m.ver s).con i t).reporte op).resultado with
    | seHizo => exact absurd hx hr'
    | noHaciaFalta => exact noHaciaFalta_no_cambia _ op hx
    | noSeHizo => rw [noSeHizo_no_cambia _ op hx]; exact ⟨rfl, rfl, rfl⟩
  have e := Grafo.mismoContenido_de_campos (m.ver s) _ hc.1 hc.2.1 hc.2.2
  exact
    { inyectiva := e.inyectiva
      orden := e.orden
      nodos_ida := fun x hx => he.nodos_ida x (e.nodos_ida x hx)
      nodos_vuelta := fun j hj => by
        obtain ⟨k, hk, rfl⟩ := he.nodos_vuelta j hj
        exact e.nodos_vuelta k hk
      rels_ida := fun r hr => he.rels_ida r (e.rels_ida r hr)
      rels_vuelta := fun r hr => by
        obtain ⟨k, hk, rfl⟩ := he.rels_vuelta r hr
        exact e.rels_vuelta k hk
      hechos_ida := fun x hx => by
        obtain ⟨y, hy, c⟩ := e.hechos_ida x hx
        obtain ⟨z, hz, c'⟩ := he.hechos_ida y hy
        exact ⟨z, hz, ⟨by rw [c'.sujeto, c.sujeto]; simp [Sujeto.ren_id], by rw [c'.autor, c.autor],
          by rw [c'.como, c.como], by rw [c'.dice, c.dice],
          fun hn => by rw [c'.cuando (by rw [c.como]; exact hn), c.cuando hn]; rfl⟩⟩
      hechos_vuelta := fun z hz => by
        obtain ⟨y, hy, c'⟩ := he.hechos_vuelta z hz
        obtain ⟨x, hx, c⟩ := e.hechos_vuelta y hy
        exact ⟨x, hx, ⟨by rw [c'.sujeto, c.sujeto]; simp [Sujeto.ren_id], by rw [c'.autor, c.autor],
          by rw [c'.como, c.como], by rw [c'.dice, c.dice],
          fun hn => by rw [c'.cuando (by rw [c.como]; exact hn), c.cuando hn]; rfl⟩⟩ }

/-! ## Implementaciones que no cumplen -/

/-- El que reutiliza una identidad: si al aplicar una operación aparece un nodo con la
    identidad de una relación que ya estaba, no cumple. -/
theorem queReutiliza_no_cumple (m : ModuloGrafo S) (s : S) (op : Op)
    (e : (m.ver s).Estructura) (r : Relacion) (hr : r ∈ (m.ver s).relaciones)
    (hno : r.ident ∉ (m.ver s).nodos) (hj : r.ident ∈ (m.ver (m.paso s op)).nodos) :
    ¬ m.Cumple := by
  intro h
  exact (nodo_nuevo_no_usado m h s op e r.ident hj hno).2 (Or.inr ⟨r, hr, rfl⟩)

/-- El que pierde un hecho declarado no cumple. -/
theorem quePierde_no_cumple (m : ModuloGrafo S) (s : S) (op : Op) (f : Hecho)
    (hm : f ∈ (m.ver s).hechos) (hf : f.firme = true)
    (hno : f ∉ (m.ver (m.paso s op)).hechos) : ¬ m.Cumple :=
  fun h => hno (no_quita_firmes m h s op f hm hf)

/-! ## El contrato se puede cumplir -/

/-- El modelo de referencia, visto como implementación de sí mismo. Su estado es un grafo
    bien formado. -/
def referencia : ModuloGrafo GrafoBien :=
  { vacio := ⟨Grafo.vacio, vacio_bien⟩
    ver := fun s => s.val
    paso := fun s op => ⟨s.val.paso op, paso_bien _ s.property op⟩
    creado := fun s op => s.val.creado op
    reporte := fun s op => s.val.reporte op }

theorem referencia_cumple : referencia.Cumple :=
  { nace_vacio := ⟨rfl, rfl, rfl⟩
    fiel := fun s _ =>
      ⟨s.val.siguiente, s.val.reloj, s.property.libre, Grafo.Equiv.refl _, rfl, rfl⟩ }

/-- En la referencia, mirar una secuencia es correr la secuencia en el modelo. -/
theorem referencia_pasos (s : GrafoBien) (ops : List Op) :
    (referencia.ver (referencia.pasos s ops)) = s.val.pasos ops := by
  induction ops generalizing s with
  | nil => rfl
  | cons op ops ih => simp only [pasos, Grafo.pasos]; rw [ih]; rfl

/-! ## El reloj y las identidades salen de Puertos -/

/-- Una implementación de Grafo atada a sus dos puertos. `mi` y `mr` dicen qué mundo de cada
    puerto lleva el estado. La identidad y el instante de cada operación son los que el puerto
    entrega, y el estado no usa nada que el puerto no haya entregado ya. -/
structure ConPuertos (m : ModuloGrafo S) {WI WR : Type} (ids : PuertoIdentidades WI Ident)
    (rel : PuertoReloj WR) (mi : S → WI) (mr : S → WR) : Prop where
  nace_vacio : (m.ver m.vacio).nodos = [] ∧ (m.ver m.vacio).relaciones = [] ∧
    (m.ver m.vacio).hechos = []
  /-- Toda identidad que se ve en el grafo la entregó el puerto. -/
  usadas : ∀ s i, (m.ver s).usa i → i ∈ ids.usadas (mi s)
  /-- Todo hecho que no es calculado tiene un instante que el reloj ya dejó atrás. -/
  anteriores : ∀ s, ∀ h ∈ (m.ver s).hechos, h.como ≠ .calculado → h.cuando ≤ rel.piso (mr s)
  /-- Aplicar y mirar da el mismo contenido que aplicar en el modelo con la identidad y el
      instante que entregan los puertos. -/
  fiel : ∀ s op,
    Grafo.MismoContenido
      (((m.ver s).con (ids.nueva (mi s)).1 (rel.ahora (mr s)).1).paso op) (m.ver (m.paso s op)) ∧
    m.creado s op = ((m.ver s).con (ids.nueva (mi s)).1 (rel.ahora (mr s)).1).creado op ∧
    m.reporte s op = ((m.ver s).con (ids.nueva (mi s)).1 (rel.ahora (mr s)).1).reporte op

/-- Una implementación atada a puertos que cumplen su contrato cumple el contrato de Grafo. Lo
    que el contrato pedía como "alguna identidad libre y algún instante libre" lo dan
    PUE-27 (una identidad nueva no estaba usada) y PUE-26 (el instante nuevo es mayor que
    todos los anteriores). -/
theorem ConPuertos.cumple (m : ModuloGrafo S) {WI WR : Type} (ids : PuertoIdentidades WI Ident)
    (rel : PuertoReloj WR) (mi : S → WI) (mr : S → WR) (h : m.ConPuertos ids rel mi mr)
    (hi : ids.Cumple) (hr : rel.Cumple) : m.Cumple :=
  { nace_vacio := h.nace_vacio
    fiel := fun s op =>
      ⟨(ids.nueva (mi s)).1, (rel.ahora (mr s)).1,
        ⟨fun hn => hi.es_nueva (mi s) (h.usadas s _ (Or.inl hn)),
         fun r hr' e => hi.es_nueva (mi s) (h.usadas s _ (Or.inr ⟨r, hr', e⟩)),
         fun f hf hnc => Nat.lt_of_le_of_lt (h.anteriores s f hf hnc) (hr.avanza (mr s))⟩,
        (h.fiel s op).1, (h.fiel s op).2.1, (h.fiel s op).2.2⟩ }

/-- La identidad que una operación crea es la siguiente libre del modelo. -/
theorem creado_es_siguiente (g : Grafo) (op : Op) (j : Ident) (h : g.creado op = some j) :
    j = g.siguiente := by
  cases op with
  | suma o => simp only [Grafo.creado] at h; split at h <;> simp at h; exact h.symm
  | descartar x => cases h
  | limpiarCalculados => cases h
  | recalcular c => cases h

/-- Ninguna identidad se reutiliza, dicho con el puerto: todo nodo que aparece con una
    operación lleva la identidad que el puerto entregó para esa operación, y el puerto no la
    había entregado antes. -/
theorem ConPuertos.nodo_nuevo (m : ModuloGrafo S) {WI WR : Type}
    (ids : PuertoIdentidades WI Ident) (rel : PuertoReloj WR) (mi : S → WI) (mr : S → WR)
    (h : m.ConPuertos ids rel mi mr) (hi : ids.Cumple) (hr : rel.Cumple) (s : S) (op : Op)
    (e : (m.ver s).Estructura) (j : Ident) (hj : j ∈ (m.ver (m.paso s op)).nodos)
    (hno : j ∉ (m.ver s).nodos) : j = (ids.nueva (mi s)).1 ∧ j ∉ ids.usadas (mi s) := by
  have hc := (nodo_nuevo_no_usado m (ConPuertos.cumple m ids rel mi mr h hi hr) s op e j hj hno).1
  rw [(h.fiel s op).2.1] at hc
  have := creado_es_siguiente _ op j hc
  have hx : j = (ids.nueva (mi s)).1 := this
  exact ⟨hx, hx ▸ hi.es_nueva (mi s)⟩

/-- El reloj de un paso del modelo no retrocede. -/
theorem paso_reloj (g : Grafo) (op : Op) : g.reloj ≤ (g.paso op).reloj := by
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with h | h <;> rw [h]
    · exact Nat.le_refl _
    · exact Nat.le_succ _
  | descartar x => simp only [Grafo.paso]; split <;> simp
  | limpiarCalculados => exact Nat.le_succ _
  | recalcular c => exact Nat.le_succ _

/-- El estado de la referencia atada a los puertos de referencia: un grafo bien formado cuyo
    reloj ya pasó de cero (el reloj de referencia entrega instantes desde 1). -/
abbrev GrafoConReloj := { g : Grafo // g.Bien ∧ 1 ≤ g.reloj }

/-- El modelo, atado a los puertos de referencia. -/
def referenciaConPuertos : ModuloGrafo GrafoConReloj :=
  { vacio := ⟨{ Grafo.vacio with reloj := 1 }, by
      refine ⟨⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩, Nat.le_refl _⟩ <;> simp [Grafo.vacio]⟩
    ver := fun s => s.val
    paso := fun s op =>
      ⟨s.val.paso op, paso_bien _ s.property.1 op,
        Nat.le_trans s.property.2 (paso_reloj _ op)⟩
    creado := fun s op => s.val.creado op
    reporte := fun s op => s.val.reporte op }

/-- El contrato atado a puertos se puede cumplir: el modelo con sus contadores es el caso de
    los puertos de referencia. -/
theorem referenciaConPuertos_cumple :
    referenciaConPuertos.ConPuertos PuertoIdentidades.referencia PuertoReloj.referencia
      (fun s => s.val.siguiente) (fun s => s.val.reloj - 1) := by
  refine ⟨⟨rfl, rfl, rfl⟩, ?_, ?_, ?_⟩
  · intro s i hu
    simp only [PuertoIdentidades.referencia, List.mem_range]
    rcases hu with hu | ⟨r, hr, rfl⟩
    · exact s.property.1.nodos_usados i hu
    · exact s.property.1.rels_usadas r hr
  · intro s f hf hnc
    have := s.property.1.hechos_antes f hf hnc
    simp only [PuertoReloj.referencia, id]
    exact Nat.le_sub_one_of_lt this
  · intro s op
    have e : (referenciaConPuertos.ver s).con
        (PuertoIdentidades.referencia.nueva s.val.siguiente).1
        (PuertoReloj.referencia.ahora (s.val.reloj - 1)).1 = s.val := by
      have h1 : s.val.reloj - 1 + 1 = s.val.reloj := Nat.sub_add_cancel s.property.2
      simp [referenciaConPuertos, Grafo.con, PuertoIdentidades.referencia,
        PuertoReloj.referencia, h1]
    rw [e]
    exact ⟨Grafo.Equiv.refl _, rfl, rfl⟩

end ModuloGrafo

end SldbSpec
