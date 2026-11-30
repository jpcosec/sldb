/-
  El modelo de Anclaje: el ancla, el ancla vigente, "cambió afuera" y las tres operaciones que
  escriben en el grafo.

  `docs/spec/estructuras.md`, "Ancla": dónde ("cómo encontrar la parte ahora"), qué se vio ("el
  contenido de la parte y su huella") y con qué regla se leyó.

  El grafo no conoce el ancla (`Basico.lean`). Para él es una carga que guarda sin leer.
  Anclaje es el dueño: dice cómo se escribe un ancla como carga y cómo se lee de vuelta, cuál
  es la vigente, y define anclar, notar un cambio y anclar de nuevo como secuencias de
  operaciones de Grafo (`crearNodo` y `anotar`).

  Los invariantes de este archivo eran del modelo del grafo (`P3_Identidad.lean`,
  `P7_Sosten.lean`, `P1_Relaciones.lean`, `P5_Tipos.lean`). Ahora son de Anclaje:
  - anclar crea un nodo y nada más;
  - notar un cambio solo observa;
  - sin ancla no se siente;
  - no hay reconexión sola: las anclas solo cambian al anclar o al anclar de nuevo;
  - ningún paso quita un ancla;
  - no hay observación sin sensor.

  El último no lo garantiza Grafo solo: `anotar` acepta una observación de cualquiera. Vale
  sobre las operaciones del sistema, que no incluyen anotar una observación a mano
  (`Op.cruda`).

  "Cambió afuera" (`Grafo.cambiado`) es lo que antes se llamaba "movido" en el modelo del
  grafo. "Movido" queda solo para el estado de Sostén.

  DECISIÓN PENDIENTE (JP confirma; fija la 14 y la 15 de `README.md` de una manera): notar un
  cambio ya no decide por la huella. Deja dicho lo que comprobar encontró, y comprobar decide
  por lo que la regla observa (`Modulos/Anclaje.lean`). Antes un cambio con la misma huella se
  veía al comprobar y no quedaba en el grafo.
-/
import SldbSpec.Pasos
import SldbSpec.P1_Relaciones
import SldbSpec.P3_Identidad
import SldbSpec.P7_NadaSeBorra
import SldbSpec.Equivalencia

namespace SldbSpec

/-! ## El ancla y su carga -/

/-- Un ancla: el punto donde un nodo está atado a una parte de afuera. Es el sensor.
    Recuerda dónde estaba la parte, qué se vio (el contenido y su huella) y con qué regla se
    leyó. -/
structure Ancla where
  nodo : Ident
  donde : String
  contenido : String
  huella : Nat
  regla : String
  cuando : Nat
  deriving DecidableEq, Repr

/-- Lo que se vio, como carga. -/
def Ancla.cargaVisto (donde contenido regla : String) (huella : Nat) : Carga :=
  ⟨"ancla.visto", [donde, contenido, regla], [huella]⟩

/-- Que lo de afuera ya no coincide, como carga. Sin huella: la parte desapareció. -/
def Ancla.cargaCambio : Option Nat → Carga
  | some h => ⟨"ancla.cambio", [], [h]⟩
  | none => ⟨"ancla.cambio", [], []⟩

/-- Que se ancló de nuevo, y por qué, como carga. -/
def Ancla.cargaReanclado (motivo : String) : Carga := ⟨"ancla.reanclado", [motivo], []⟩

/-- Leer un hecho como ancla: un hecho observado sobre un nodo, con la carga de lo visto. -/
def Hecho.ancla? (h : Hecho) : Option Ancla :=
  match h.sujeto, h.como, h.dice with
  | .nodo n, .observado, .dato c =>
    if c.clase = "ancla.visto" then
      match c.textos, c.numeros with
      | [d, co, r], [hu] => some ⟨n, d, co, hu, r, h.cuando⟩
      | _, _ => none
    else none
  | _, _, _ => none

/-- Ida y vuelta: lo que Anclaje escribe como carga se lee como la misma ancla. -/
theorem Hecho.ancla?_visto (n : Ident) (au : Autor) (t : Nat) (d c r : String) (hu : Nat) :
    (⟨.nodo n, au, .observado, t, .dato (Ancla.cargaVisto d c r hu)⟩ : Hecho).ancla? =
      some ⟨n, d, c, hu, r, t⟩ := by
  simp [Hecho.ancla?, Ancla.cargaVisto]

/-- Vuelta e ida: un hecho que se lee como ancla es un hecho observado sobre su nodo, en su
    instante, con la carga de esa ancla. -/
theorem Hecho.ancla?_some {h : Hecho} {a : Ancla} (e : h.ancla? = some a) :
    h.sujeto = .nodo a.nodo ∧ h.como = .observado ∧ h.cuando = a.cuando ∧
    h.dice = .dato (Ancla.cargaVisto a.donde a.contenido a.regla a.huella) := by
  unfold Hecho.ancla? at e
  split at e
  · rename_i n c hs hc hd
    split at e
    · rename_i hcl
      split at e
      · rename_i d co r hu ht hn
        cases e
        refine ⟨hs, hc, rfl, ?_⟩
        rw [hd]
        cases c
        simp only at hcl ht hn
        simp [Ancla.cargaVisto, hcl, ht, hn]
      · cases e
    · cases e
  · cases e

theorem Hecho.ancla?_no_observado {h : Hecho} (e : h.como ≠ .observado) : h.ancla? = none := by
  cases x : h.ancla? with
  | none => rfl
  | some a => exact absurd (Hecho.ancla?_some x).2.1 e

/-- Las anclas de un grafo: lo que se lee de sus hechos. -/
def Grafo.anclas (g : Grafo) : List Ancla := g.hechos.filterMap Hecho.ancla?

theorem mem_anclas {g : Grafo} {a : Ancla} :
    a ∈ g.anclas ↔ ∃ h ∈ g.hechos, h.ancla? = some a := by
  simp [Grafo.anclas, List.mem_filterMap]

/-- Un ancla ata a un nodo que existe. -/
theorem anclas_en_nodos {g : Grafo} (b : g.Bien) : ∀ a ∈ g.anclas, a.nodo ∈ g.nodos := by
  intro a ha
  obtain ⟨h, hh, e⟩ := mem_anclas.mp ha
  have := b.hechos_de_algo h hh
  rw [(Hecho.ancla?_some e).1] at this
  exact this

/-- Toda ancla es anterior al reloj. -/
theorem anclas_antes {g : Grafo} (b : g.Bien) : ∀ a ∈ g.anclas, a.cuando < g.reloj := by
  intro a ha
  obtain ⟨h, hh, e⟩ := mem_anclas.mp ha
  have s := Hecho.ancla?_some e
  rw [← s.2.2.1]
  exact b.hechos_antes h hh (by rw [s.2.1]; simp)

/-- Toda ancla es anterior a un instante libre. -/
theorem anclas_antes_de {g : Grafo} {t : Nat}
    (hl : ∀ h ∈ g.hechos, h.como ≠ .calculado → h.cuando < t) : ∀ a ∈ g.anclas, a.cuando < t := by
  intro a ha
  obtain ⟨h, hh, e⟩ := mem_anclas.mp ha
  have s := Hecho.ancla?_some e
  rw [← s.2.2.1]
  exact hl h hh (by rw [s.2.1]; simp)

/-! ## El ancla vigente -/

/-- La más nueva de una lista de anclas, por instante y no por posición. -/
def masNueva : List Ancla → Option Ancla
  | [] => none
  | a :: as =>
    match masNueva as with
    | none => some a
    | some b => if b.cuando < a.cuando then some a else some b

theorem masNueva_mem : ∀ {l : List Ancla} {a : Ancla}, masNueva l = some a → a ∈ l
  | [], _, h => by simp [masNueva] at h
  | x :: xs, a, h => by
    simp only [masNueva] at h
    cases hx : masNueva xs with
    | none => rw [hx] at h; simp at h; simp [h]
    | some b =>
      rw [hx] at h
      simp only at h
      split at h
      · simp at h; simp [h]
      · simp at h; subst h; exact List.mem_cons_of_mem _ (masNueva_mem hx)

theorem masNueva_none : ∀ {l : List Ancla}, masNueva l = none → l = []
  | [], _ => rfl
  | x :: xs, h => by
    simp only [masNueva] at h
    cases hx : masNueva xs with
    | none => rw [hx] at h; simp at h
    | some b => rw [hx] at h; simp only at h; split at h <;> simp at h

/-- Si la primera es más nueva que todas las demás, es la más nueva. -/
theorem masNueva_cons_nueva {l : List Ancla} {a : Ancla} (h : ∀ b ∈ l, b.cuando < a.cuando) :
    masNueva (a :: l) = some a := by
  simp only [masNueva]
  cases hx : masNueva l with
  | none => rfl
  | some b => simp [h b (masNueva_mem hx)]

/-- La más nueva no depende del orden de la lista, si es estrictamente más nueva que las
    demás. -/
theorem masNueva_estricta : ∀ {l : List Ancla} {a : Ancla}, a ∈ l →
    (∀ b ∈ l, b ≠ a → b.cuando < a.cuando) → masNueva l = some a
  | [], _, h, _ => by cases h
  | x :: xs, a, hm, hmax => by
    simp only [masNueva]
    by_cases hx : x = a
    · subst hx
      cases hr : masNueva xs with
      | none => rfl
      | some b =>
        by_cases hb : b = x
        · simp [hb]
        · simp [hmax b (List.mem_cons_of_mem _ (masNueva_mem hr)) hb]
    · have ha : a ∈ xs := by
        rcases List.mem_cons.mp hm with e | e
        · exact absurd e.symm hx
        · exact e
      have ih := masNueva_estricta ha (fun b hb => hmax b (List.mem_cons_of_mem _ hb))
      rw [ih]
      have := hmax x (by simp) hx
      simp [Nat.lt_asymm this]

/-- El ancla vigente de un nodo: la más nueva de las suyas. -/
def Grafo.anclaVigente (g : Grafo) (n : Ident) : Option Ancla :=
  masNueva (g.anclas.filter (fun a => a.nodo == n))

theorem anclaVigente_some {g : Grafo} {n : Ident} {an : Ancla}
    (h : g.anclaVigente n = some an) : an ∈ g.anclas ∧ an.nodo = n := by
  have := masNueva_mem h
  simp [List.mem_filter] at this
  exact this

/-- El ancla vigente solo depende de las anclas. -/
theorem anclaVigente_congr {g g' : Grafo} (h : g'.anclas = g.anclas) (n : Ident) :
    g'.anclaVigente n = g.anclaVigente n := by
  simp [Grafo.anclaVigente, h]

/-- Un ancla nueva, más nueva que todas, pasa a ser la vigente de su nodo. -/
theorem anclaVigente_nueva {g g' : Grafo} {a : Ancla} (h : g'.anclas = a :: g.anclas)
    (hn : ∀ b ∈ g.anclas, b.cuando < a.cuando) : g'.anclaVigente a.nodo = some a := by
  simp only [Grafo.anclaVigente, h, List.filter_cons, beq_self_eq_true, ite_true]
  apply masNueva_cons_nueva
  intro b hb
  exact hn b (List.mem_filter.mp hb).1

/-- Y no cambia la vigente de los demás nodos. -/
theorem anclaVigente_otro {g g' : Grafo} {a : Ancla} (h : g'.anclas = a :: g.anclas)
    (m : Ident) (hm : a.nodo ≠ m) : g'.anclaVigente m = g.anclaVigente m := by
  simp [Grafo.anclaVigente, h, hm]

/-! ## Las operaciones, como secuencias de operaciones de Grafo -/

/-- Anclar: nace un nodo (`crearNodo`) y se anota lo que se vio (`anotar`). Un cálculo no
    ancla. -/
def Grafo.anclar (g : Grafo) (au : Autor) (donde contenido : String) (huella : Nat)
    (regla : String) : Grafo :=
  if au.esCalculo then g else
    (g.paso (.suma (.crearNodo au))).paso
      (.suma (.anotar au (.nodo g.siguiente) true (Ancla.cargaVisto donde contenido regla huella)))

/-- Notar un cambio: se anota, como observación, que lo de afuera ya no coincide con lo que
    el ancla vigente vio. Sin ancla no se anota nada. -/
def Grafo.notarCambio (g : Grafo) (au : Autor) (n : Ident) (huella : Option Nat) : Grafo :=
  match g.anclaVigente n with
  | none => g
  | some _ => g.paso (.suma (.anotar au (.nodo n) true (Ancla.cargaCambio huella)))

/-- Anclar de nuevo un nodo que ya existe: se anota lo que se ve ahora y se declara el
    motivo. -/
def Grafo.reanclar (g : Grafo) (au : Autor) (n : Ident) (donde contenido : String)
    (huella : Nat) (regla motivo : String) : Grafo :=
  if n ∈ g.nodos ∧ au.esCalculo = false then
    (g.paso (.suma (.anotar au (.nodo n) true (Ancla.cargaVisto donde contenido regla huella)))).paso
      (.suma (.anotar au (.nodo n) false (Ancla.cargaReanclado motivo)))
  else g

/-- Lo que deja anclar, escrito entero. -/
theorem anclar_eq (g : Grafo) (au : Autor) (donde contenido : String) (hu : Nat)
    (regla : String) (hau : au.esCalculo = false) :
    g.anclar au donde contenido hu regla =
      { nodos := g.siguiente :: g.nodos
        relaciones := g.relaciones
        hechos :=
          ⟨.nodo g.siguiente, au, .observado, g.reloj + 1,
            .dato (Ancla.cargaVisto donde contenido regla hu)⟩ ::
          ⟨.nodo g.siguiente, au, .declarado, g.reloj, .existe⟩ :: g.hechos
        siguiente := g.siguiente + 2
        reloj := g.reloj + 2 } := by
  simp [Grafo.anclar, Grafo.paso, Grafo.aplicar, OpSuma.delta, hau, Grafo.existe]

/-- Lo que deja anclar de nuevo, escrito entero. -/
theorem reanclar_eq (g : Grafo) (au : Autor) (n : Ident) (donde contenido : String) (hu : Nat)
    (regla motivo : String) (hn : n ∈ g.nodos) (hau : au.esCalculo = false) :
    g.reanclar au n donde contenido hu regla motivo =
      { nodos := g.nodos
        relaciones := g.relaciones
        hechos :=
          ⟨.nodo n, au, .declarado, g.reloj + 1, .dato (Ancla.cargaReanclado motivo)⟩ ::
          ⟨.nodo n, au, .observado, g.reloj,
            .dato (Ancla.cargaVisto donde contenido regla hu)⟩ :: g.hechos
        siguiente := g.siguiente + 2
        reloj := g.reloj + 2 } := by
  simp [Grafo.reanclar, Grafo.paso, Grafo.aplicar, OpSuma.delta, hau, hn, Grafo.existe]

/-- Lo que deja notar un cambio en un nodo anclado. -/
theorem notarCambio_eq (g : Grafo) (au : Autor) (n : Ident) (hu : Option Nat) (an : Ancla)
    (hv : g.anclaVigente n = some an) (hn : n ∈ g.nodos) :
    g.notarCambio au n hu =
      { nodos := g.nodos
        relaciones := g.relaciones
        hechos := ⟨.nodo n, au, .observado, g.reloj, .dato (Ancla.cargaCambio hu)⟩ :: g.hechos
        siguiente := g.siguiente + 1
        reloj := g.reloj + 1 } := by
  simp [Grafo.notarCambio, hv, Grafo.paso, Grafo.aplicar, OpSuma.delta, hn, Grafo.existe]

theorem cargaCambio_no_es_ancla (s : Sujeto) (au : Autor) (co : Como) (t : Nat)
    (hu : Option Nat) : (⟨s, au, co, t, .dato (Ancla.cargaCambio hu)⟩ : Hecho).ancla? = none := by
  cases s <;> cases co <;> cases hu <;> simp [Hecho.ancla?, Ancla.cargaCambio]

/-! ## Anclar crea un nodo y nada más -/

/-- Lo que hace anclar, cuando lo pide una persona o un agente: un nodo, su ancla y lo que
    se vio. Ninguna relación. JP, 2026-11-27: "un anclaje crea solo un nodo". -/
theorem anclar_un_nodo (g : Grafo) (b : g.Bien) (au : Autor) (donde contenido : String)
    (hu : Nat) (regla : String) (hau : au.esCalculo = false) :
    let g' := g.anclar au donde contenido hu regla
    g'.nodos = g.siguiente :: g.nodos ∧
    g'.relaciones = g.relaciones ∧
    g'.anclaVigente g.siguiente =
      some ⟨g.siguiente, donde, contenido, hu, regla, g.reloj + 1⟩ := by
  refine ⟨by rw [anclar_eq g au donde contenido hu regla hau],
    by rw [anclar_eq g au donde contenido hu regla hau], ?_⟩
  have ha : (g.anclar au donde contenido hu regla).anclas =
      ⟨g.siguiente, donde, contenido, hu, regla, g.reloj + 1⟩ :: g.anclas := by
    rw [anclar_eq g au donde contenido hu regla hau]
    simp [Grafo.anclas, List.filterMap_cons, Hecho.ancla?, Ancla.cargaVisto]
  exact anclaVigente_nueva (a := ⟨g.siguiente, donde, contenido, hu, regla, g.reloj + 1⟩) ha
    (fun x hx => Nat.lt_succ_of_lt (anclas_antes b x hx))

/-- Un cálculo no ancla: el grafo queda igual. -/
theorem calculo_no_ancla (g : Grafo) (au : Autor) (donde contenido : String) (hu : Nat)
    (regla : String) (hau : au.esCalculo = true) :
    g.anclar au donde contenido hu regla = g := by
  simp [Grafo.anclar, hau]

/-- Se puede anclar sobre el grafo vacío, sin haber declarado ninguna clase, eje ni tipo de
    relación, y el resultado está bien formado (JP, 2026-11-27: el núcleo no les pone nombre a
    los nodos). Es lo único del principio 5 que garantiza el kernel: para entrar no se exige
    un tipo. -/
theorem anclar_sin_tipos (au : Autor) (d c : String) (hu : Nat) (r : String)
    (hau : au.esCalculo = false) :
    let g := Grafo.vacio.anclar au d c hu r
    g.Bien ∧ g.nodos = [0] ∧ g.relaciones = [] := by
  refine ⟨?_, ?_, ?_⟩
  · simp only [Grafo.anclar, hau, Bool.false_eq_true, ite_false]
    exact paso_bien _ (paso_bien _ vacio_bien _) _
  · rw [anclar_eq _ au d c hu r hau]; rfl
  · rw [anclar_eq _ au d c hu r hau]; rfl

/-- Anclar dos veces lo mismo (mismo lugar, mismo contenido, misma huella, misma regla) da
    dos nodos distintos y no los declara la misma cosa. Juntarlos es otro paso, que alguien
    declara (README, "Entrar y volver a salir": anclar, juntar, sintetizar). -/
theorem anclar_igual_no_une (g : Grafo) (b : g.Bien) (au : Autor) (d c : String) (hu : Nat)
    (r : String) (hau : au.esCalculo = false) (misma : Ident) :
    let g1 := g.anclar au d c hu r
    let g2 := g1.anclar au d c hu r
    g.siguiente ∈ g2.nodos ∧ g1.siguiente ∈ g2.nodos ∧ g.siguiente ≠ g1.siguiente ∧
    ¬ g2.mismaQue misma g.siguiente g1.siguiente := by
  simp only
  rw [anclar_eq _ au d c hu r hau, anclar_eq g au d c hu r hau]
  refine ⟨by simp, by simp, by simp, ?_⟩
  intro ⟨x, hx, _, _, hd, _⟩
  simp only at hx hd
  have := b.nodos_usados _ (b.extremos x hx).2.1
  rw [hd] at this
  exact absurd (Nat.lt_of_succ_lt (Nat.lt_of_succ_lt this)) (Nat.lt_irrefl _)

/-- Anclar de nuevo no crea un nodo: es el mismo, con un ancla más, y queda declarado por
    quién y por qué. -/
theorem reanclar_mismo_nodo (g : Grafo) (b : g.Bien) (au : Autor) (n : Ident)
    (donde contenido : String) (hu : Nat) (regla motivo : String) (hn : n ∈ g.nodos)
    (hau : au.esCalculo = false) :
    let g' := g.reanclar au n donde contenido hu regla motivo
    g'.nodos = g.nodos ∧
    g'.anclaVigente n = some ⟨n, donde, contenido, hu, regla, g.reloj⟩ ∧
    (⟨.nodo n, au, .declarado, g.reloj + 1, .dato (Ancla.cargaReanclado motivo)⟩ : Hecho) ∈
      g'.hechos := by
  have e := reanclar_eq g au n donde contenido hu regla motivo hn hau
  refine ⟨by rw [e], ?_, by rw [e]; simp⟩
  have ha : (g.reanclar au n donde contenido hu regla motivo).anclas =
      ⟨n, donde, contenido, hu, regla, g.reloj⟩ :: g.anclas := by
    rw [e]
    simp [Grafo.anclas, List.filterMap_cons, Hecho.ancla?, Ancla.cargaVisto]
  exact anclaVigente_nueva (a := ⟨n, donde, contenido, hu, regla, g.reloj⟩) ha
    (fun x hx => anclas_antes b x hx)

/-! ## El afuera perturba pero no instruye -/

/-- Notar un cambio afuera no toca nodos, relaciones ni anclas. A lo más agrega un hecho
    observado. Qué se sigue de eso lo decide la red (Sostén), no el archivo. -/
theorem notarCambio_solo_observa (g : Grafo) (au : Autor) (n : Ident) (hu : Option Nat) :
    let g' := g.notarCambio au n hu
    g'.nodos = g.nodos ∧ g'.relaciones = g.relaciones ∧ g'.anclas = g.anclas ∧
    (g'.hechos = g.hechos ∨
      g'.hechos = ⟨.nodo n, au, .observado, g.reloj, .dato (Ancla.cargaCambio hu)⟩ :: g.hechos) := by
  simp only [Grafo.notarCambio]
  cases hv : g.anclaVigente n with
  | none => simp
  | some an =>
    simp only
    rcases suma_nada_o_aplica g (.anotar au (.nodo n) true (Ancla.cargaCambio hu)) with h | h
    · simp [h]
    · rw [h]
      simp only [Grafo.aplicar, OpSuma.delta]
      split
      · simp [Grafo.anclas, cargaCambio_no_es_ancla]
      · simp [Delta.nada, Grafo.anclas]

/-- Un nodo sin ancla no siente nada: "sldb siente del afuera solo lo que tiene sensor". El
    grafo queda exactamente igual. -/
theorem sin_ancla_no_siente (g : Grafo) (au : Autor) (n : Ident) (hu : Option Nat)
    (hv : g.anclaVigente n = none) : g.notarCambio au n hu = g := by
  simp [Grafo.notarCambio, hv]

/-! ## Las operaciones de Anclaje, como conjunto cerrado -/

/-- Las tres operaciones de Anclaje que escriben en el grafo. -/
inductive OpAncla where
  | anclar (au : Autor) (donde contenido : String) (huella : Nat) (regla : String)
  | notarCambio (au : Autor) (n : Ident) (huella : Option Nat)
  | reanclar (au : Autor) (n : Ident) (donde contenido : String) (huella : Nat)
      (regla motivo : String)

def Grafo.pasoAncla (g : Grafo) : OpAncla → Grafo
  | .anclar au d c h r => g.anclar au d c h r
  | .notarCambio au n h => g.notarCambio au n h
  | .reanclar au n d c h r m => g.reanclar au n d c h r m

/-- Una operación de Grafo cruda: anota una observación sin pasar por Anclaje. Grafo la
    acepta. El sistema no la expone. -/
def Op.cruda : Op → Bool
  | .suma (.anotar _ _ true _) => true
  | _ => false

/-- Una operación de Grafo, o una de Anclaje. -/
inductive OpConAncla where
  | grafo (op : Op)
  | ancla (o : OpAncla)

def OpConAncla.permitida : OpConAncla → Prop
  | .grafo op => op.cruda = false
  | .ancla _ => True

def Grafo.pasoCA (g : Grafo) : OpConAncla → Grafo
  | .grafo op => g.paso op
  | .ancla o => g.pasoAncla o

def Grafo.pasosCA (g : Grafo) : List OpConAncla → Grafo
  | [] => g
  | o :: os => (g.pasoCA o).pasosCA os

/-- Las operaciones de Anclaje conservan un grafo bien formado: son pasos de Grafo. -/
theorem pasoAncla_bien (g : Grafo) (b : g.Bien) (o : OpAncla) : (g.pasoAncla o).Bien := by
  cases o with
  | anclar au d c h r =>
    simp only [Grafo.pasoAncla, Grafo.anclar]
    split
    · exact b
    · exact paso_bien _ (paso_bien _ b _) _
  | notarCambio au n h =>
    simp only [Grafo.pasoAncla, Grafo.notarCambio]
    split
    · exact b
    · exact paso_bien _ b _
  | reanclar au n d c h r m =>
    simp only [Grafo.pasoAncla, Grafo.reanclar]
    split
    · exact paso_bien _ (paso_bien _ b _) _
    · exact b

/-- Ninguna operación de Anclaje quita un hecho observado o declarado. -/
theorem pasoAncla_firmes (g : Grafo) (o : OpAncla) (h : Hecho) (hm : h ∈ g.hechos)
    (hf : h.firme = true) : h ∈ (g.pasoAncla o).hechos := by
  cases o with
  | anclar au d c hu r =>
    simp only [Grafo.pasoAncla, Grafo.anclar]
    split
    · exact hm
    · exact paso_firmes _ _ h (paso_firmes _ _ h hm hf) hf
  | notarCambio au n hu =>
    simp only [Grafo.pasoAncla, Grafo.notarCambio]
    split
    · exact hm
    · exact paso_firmes _ _ h hm hf
  | reanclar au n d c hu r m =>
    simp only [Grafo.pasoAncla, Grafo.reanclar]
    split
    · exact paso_firmes _ _ h (paso_firmes _ _ h hm hf) hf
    · exact hm

/-! ## No hay reconexión sola, y ningún paso quita un ancla -/

theorem filterMap_filter_de {α β : Type} (f : α → Option β) (p : α → Bool) :
    ∀ l : List α, (∀ x ∈ l, p x = false → f x = none) → (l.filter p).filterMap f = l.filterMap f
  | [], _ => rfl
  | x :: xs, h => by
    have ih := filterMap_filter_de f p xs (fun y hy => h y (List.mem_cons_of_mem _ hy))
    cases hp : p x with
    | true => simp [hp, List.filterMap_cons, ih]
    | false => simp [hp, ih, h x (by simp) hp]

theorem filterMap_nada {α β : Type} (f : α → Option β) :
    ∀ l : List α, (∀ x ∈ l, f x = none) → l.filterMap f = []
  | [], _ => rfl
  | x :: xs, h => by
    simp [h x (by simp),
      filterMap_nada f xs (fun y hy => h y (List.mem_cons_of_mem _ hy))]

/-- Una operación que suma y no es cruda no deja ninguna observación. -/
theorem delta_no_observa (g : Grafo) (o : OpSuma) (hc : (Op.suma o).cruda = false) :
    ∀ h ∈ (o.delta g).hechos, h.como ≠ .observado := by
  cases o with
  | crearNodo au => simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | relacionar au t ori d => simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | decir au s p t =>
    simp only [OpSuma.delta]; split
    · cases p <;> simp
    · simp [Delta.nada]
  | retirar au s => simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | anotar au s ob c =>
    cases ob with
    | true => simp [Op.cruda] at hc
    | false => simp only [OpSuma.delta]; split <;> simp [Delta.nada]
  | aceptar au h =>
    simp only [OpSuma.delta]; split
    · simp
    · simp [Delta.nada]

/-- No hay reconexión sola, primera mitad: ninguna operación de Grafo que el sistema expone
    toca las anclas. -/
theorem paso_no_toca_anclas (g : Grafo) (op : Op) (hc : op.cruda = false) :
    (g.paso op).anclas = g.anclas := by
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with e | e <;> rw [e]
    simp only [Grafo.anclas, Grafo.aplicar, List.filterMap_append]
    rw [filterMap_nada _ _ (fun h hh =>
      Hecho.ancla?_no_observado (delta_no_observa g o hc h hh))]
    rfl
  | descartar h =>
    simp only [Grafo.paso]
    split
    · rename_i hp
      simp only [Grafo.anclas]
      apply filterMap_filter_de
      intro x _ hx
      apply Hecho.ancla?_no_observado
      simp at hx
      rw [hx, hp.2]; simp
    · rfl
  | limpiarCalculados =>
    simp only [Grafo.paso, Grafo.limpio, Grafo.noCalculados, Grafo.anclas]
    apply filterMap_filter_de
    intro x _ hx
    apply Hecho.ancla?_no_observado
    simp at hx
    rw [hx]; simp
  | recalcular c =>
    simp only [Grafo.paso, Grafo.noCalculados, Grafo.anclas, List.filterMap_append]
    rw [filterMap_nada _ _ (fun h hh =>
      Hecho.ancla?_no_observado (by rw [c.solo_calculados _ h hh]; simp))]
    simp only [List.nil_append]
    apply filterMap_filter_de
    intro x _ hx
    apply Hecho.ancla?_no_observado
    simp at hx
    rw [hx]; simp

/-- No hay reconexión sola, segunda mitad: de las operaciones de Anclaje, las anclas solo
    cambian al anclar o al anclar de nuevo. Notar un cambio no las toca (JP, 2026-11-27: "la
    reconexión es consecuencia de un anclaje nuevo, no es algo que se busque activamente"). -/
theorem anclas_solo_por_anclaje (g : Grafo) (o : OpAncla) :
    (g.pasoAncla o).anclas = g.anclas ∨
    (∃ au d c h r, o = .anclar au d c h r) ∨
    (∃ au n d c h r m, o = .reanclar au n d c h r m) := by
  cases o with
  | anclar au d c h r => exact Or.inr (Or.inl ⟨au, d, c, h, r, rfl⟩)
  | reanclar au n d c h r m => exact Or.inr (Or.inr ⟨au, n, d, c, h, r, m, rfl⟩)
  | notarCambio au n hu => exact Or.inl (notarCambio_solo_observa g au n hu).2.2.1

/-- Ningún paso de Grafo quita un ancla, ni siquiera uno crudo: un nodo tiene anclas
    sucesivas en el tiempo, y las anteriores quedan (estructuras.md, "Ancla"). Sale de que
    ningún paso quita un hecho observado. -/
theorem paso_anclas (g : Grafo) (op : Op) (a : Ancla) (ha : a ∈ g.anclas) :
    a ∈ (g.paso op).anclas := by
  obtain ⟨h, hh, e⟩ := mem_anclas.mp ha
  exact mem_anclas.mpr ⟨h, paso_firmes g op h hh
    (by simp [Hecho.firme, (Hecho.ancla?_some e).2.1]), e⟩

/-- Ninguna operación de Anclaje quita un ancla. -/
theorem pasoAncla_anclas (g : Grafo) (o : OpAncla) (a : Ancla) (ha : a ∈ g.anclas) :
    a ∈ (g.pasoAncla o).anclas := by
  obtain ⟨h, hh, e⟩ := mem_anclas.mp ha
  exact mem_anclas.mpr ⟨h, pasoAncla_firmes g o h hh
    (by simp [Hecho.firme, (Hecho.ancla?_some e).2.1]), e⟩

/-! ## No hay observación sin sensor -/

/-- Todo hecho observado habla de un nodo que tiene un ancla. "Lo que sldb sabe del afuera lo
    sabe por sensores." -/
def Grafo.observadoConAncla (g : Grafo) : Prop :=
  ∀ h ∈ g.hechos, h.como = .observado → ∃ a ∈ g.anclas, h.sujeto = .nodo a.nodo

/-- Un hecho observado que queda después de un paso que no es crudo ya estaba. -/
theorem paso_observados (g : Grafo) (op : Op) (hc : op.cruda = false) (h : Hecho)
    (hh : h ∈ (g.paso op).hechos) (ho : h.como = .observado) : h ∈ g.hechos := by
  cases op with
  | suma o =>
    rcases suma_nada_o_aplica g o with e | e <;> rw [e] at hh
    · exact hh
    · simp only [Grafo.aplicar, List.mem_append] at hh
      rcases hh with hh | hh
      · exact absurd ho (delta_no_observa g o hc h hh)
      · exact hh
  | descartar x =>
    simp only [Grafo.paso] at hh
    split at hh
    · exact (List.mem_filter.mp hh).1
    · exact hh
  | limpiarCalculados =>
    simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter] at hh
    exact hh.1
  | recalcular c =>
    simp [Grafo.paso, Grafo.noCalculados, List.mem_filter] at hh
    rcases hh with hh | hh
    · have := c.solo_calculados _ h hh; rw [this] at ho; cases ho
    · exact hh.1

/-- Ninguna operación de Grafo que el sistema expone deja una observación sin sensor. -/
theorem paso_observadoConAncla (g : Grafo) (op : Op) (hc : op.cruda = false)
    (ho : g.observadoConAncla) : (g.paso op).observadoConAncla := by
  intro h hh hco
  rw [paso_no_toca_anclas g op hc]
  exact ho h (paso_observados g op hc h hh hco) hco

/-- Lo que deja `anotar`: nada, o un hecho más. -/
theorem anotar_hechos (g : Grafo) (au : Autor) (s : Sujeto) (ob : Bool) (c : Carga) (h : Hecho)
    (hh : h ∈ (g.paso (.suma (.anotar au s ob c))).hechos) :
    h ∈ g.hechos ∨ h = ⟨s, au, if ob then .observado else .declarado, g.reloj, .dato c⟩ := by
  rcases suma_nada_o_aplica g (.anotar au s ob c) with e | e <;> rw [e] at hh
  · exact Or.inl hh
  · simp only [Grafo.aplicar, OpSuma.delta, List.mem_append] at hh
    split at hh
    · rcases hh with hh | hh
      · simp at hh; exact Or.inr hh
      · exact Or.inl hh
    · rcases hh with hh | hh
      · simp [Delta.nada] at hh
      · exact Or.inl hh

/-- Ninguna operación de Anclaje deja una observación sin sensor. -/
theorem pasoAncla_observadoConAncla (g : Grafo) (o : OpAncla) (ho : g.observadoConAncla) :
    (g.pasoAncla o).observadoConAncla := by
  have viejo : ∀ h ∈ g.hechos, h.como = .observado →
      ∃ a ∈ (g.pasoAncla o).anclas, h.sujeto = .nodo a.nodo := by
    intro h hh hc
    obtain ⟨a, ha, e⟩ := ho h hh hc
    exact ⟨a, pasoAncla_anclas g o a ha, e⟩
  intro h hh hco
  cases o with
  | anclar au d c hu r =>
    cases hau : au.esCalculo with
    | true =>
      simp only [Grafo.pasoAncla, calculo_no_ancla g au d c hu r hau] at hh ⊢
      exact ho h hh hco
    | false =>
      simp only [Grafo.pasoAncla] at hh viejo ⊢
      rw [anclar_eq g au d c hu r hau] at hh
      simp only [List.mem_cons] at hh
      rcases hh with rfl | rfl | hh
      · refine ⟨⟨g.siguiente, d, c, hu, r, g.reloj + 1⟩, ?_, rfl⟩
        rw [anclar_eq g au d c hu r hau]
        exact mem_anclas.mpr ⟨⟨.nodo g.siguiente, au, .observado, g.reloj + 1,
          .dato (Ancla.cargaVisto d c r hu)⟩, by simp, Hecho.ancla?_visto _ _ _ _ _ _ _⟩
      · cases hco
      · exact viejo h hh hco
  | notarCambio au n hu =>
    simp only [Grafo.pasoAncla] at hh viejo ⊢
    cases hv : g.anclaVigente n with
    | none =>
      rw [sin_ancla_no_siente g au n hu hv] at hh ⊢
      exact ho h hh hco
    | some an =>
      simp only [Grafo.notarCambio, hv] at hh
      rcases anotar_hechos g au (.nodo n) true _ h hh with hh | rfl
      · exact viejo h hh hco
      · have := anclaVigente_some hv
        exact ⟨an, by rw [(notarCambio_solo_observa g au n hu).2.2.1]; exact this.1,
          by rw [this.2]⟩
  | reanclar au n d c hu r m =>
    simp only [Grafo.pasoAncla] at hh viejo ⊢
    by_cases hc : n ∈ g.nodos ∧ au.esCalculo = false
    · rw [reanclar_eq g au n d c hu r m hc.1 hc.2] at hh
      simp only [List.mem_cons] at hh
      rcases hh with rfl | rfl | hh
      · cases hco
      · refine ⟨⟨n, d, c, hu, r, g.reloj⟩, ?_, rfl⟩
        rw [reanclar_eq g au n d c hu r m hc.1 hc.2]
        exact mem_anclas.mpr ⟨⟨.nodo n, au, .observado, g.reloj,
          .dato (Ancla.cargaVisto d c r hu)⟩, by simp, Hecho.ancla?_visto _ _ _ _ _ _ _⟩
      · exact viejo h hh hco
    · simp only [Grafo.reanclar, hc, ite_false] at hh ⊢
      exact ho h hh hco

/-- En todo grafo construido desde el vacío con las operaciones de Grafo que el sistema
    expone y las de Anclaje, cada observación tiene su sensor. -/
theorem desde_vacio_observadoConAncla (ops : List OpConAncla) (hp : ∀ o ∈ ops, o.permitida) :
    (Grafo.vacio.pasosCA ops).observadoConAncla := by
  suffices h : ∀ g : Grafo, g.observadoConAncla → (g.pasosCA ops).observadoConAncla from
    h _ (by intro x hx; simp [Grafo.vacio] at hx)
  induction ops with
  | nil => intro g h; exact h
  | cons o os ih =>
    intro g h
    refine ih (fun x hx => hp x (List.mem_cons_of_mem _ hx)) _ ?_
    cases o with
    | grafo op => exact paso_observadoConAncla g op (hp (.grafo op) (by simp)) h
    | ancla a => exact pasoAncla_observadoConAncla g a h

/-- Grafo solo no lo garantiza: con una operación cruda queda una observación sin sensor. -/
theorem cruda_rompe_el_sensor :
    ¬ ((Grafo.vacio.paso (.suma (.crearNodo (.persona "ana")))).paso
        (.suma (.anotar (.persona "ana") (.nodo 0) true ⟨"x", [], []⟩))).observadoConAncla := by
  intro h
  obtain ⟨a, ha, _⟩ := h ⟨.nodo 0, .persona "ana", .observado, 1, .dato ⟨"x", [], []⟩⟩
    (by simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, Grafo.vacio, Grafo.existe, Autor.esCalculo])
    rfl
  simp [Grafo.anclas, Grafo.paso, Grafo.aplicar, OpSuma.delta, Grafo.vacio, Grafo.existe,
    Autor.esCalculo, Hecho.ancla?] at ha

/-! ## Cambió afuera -/

/-- Un dicho que es un cambio notado por un sensor. -/
def Dicho.esCambio : Dicho → Bool
  | .dato c => c.clase == "ancla.cambio"
  | _ => false

/-- Un nodo anclado cambió afuera si tiene un ancla y se observó un cambio después de todas
    sus anclas, es decir, después de la vigente. El orden es el del reloj del grafo, no una
    fecha que ponga quien llama. Está dicho sin mirar el orden de las listas, para que valga
    salvo renombrar. Antes se llamaba "movido"; ese nombre queda para el estado de Sostén. -/
def Grafo.cambiado (g : Grafo) (a : Ident) : Prop :=
  (∃ an ∈ g.anclas, an.nodo = a) ∧
  ∃ h ∈ g.hechos, h.sujeto = .nodo a ∧ h.como = .observado ∧ h.dice.esCambio = true ∧
    ∀ an ∈ g.anclas, an.nodo = a → an.cuando < h.cuando

/-- Lo mismo, calculado. -/
def Grafo.cambiadoB (g : Grafo) (a : Ident) : Bool :=
  g.anclas.any (fun an => decide (an.nodo = a)) &&
  g.hechos.any (fun f => decide (f.sujeto = .nodo a) && decide (f.como = .observado)
    && f.dice.esCambio
    && g.anclas.all (fun an => !(decide (an.nodo = a)) || decide (an.cuando < f.cuando)))

theorem cambiadoB_iff (g : Grafo) (a : Ident) : g.cambiadoB a = true ↔ g.cambiado a := by
  simp only [Grafo.cambiadoB, Grafo.cambiado, Bool.and_eq_true, List.any_eq_true,
    List.all_eq_true, decide_eq_true_eq, Bool.or_eq_true, Bool.not_eq_true']
  constructor
  · intro ⟨h0, f, hf, ⟨⟨⟨h1, h2⟩, h3⟩, h4⟩⟩
    refine ⟨h0, f, hf, h1, h2, h3, fun an han e => ?_⟩
    rcases h4 an han with x | x
    · simp [e] at x
    · exact x
  · intro ⟨h0, f, hf, h1, h2, h3, h4⟩
    refine ⟨h0, f, hf, ⟨⟨⟨h1, h2⟩, h3⟩, fun an han => ?_⟩⟩
    by_cases e : an.nodo = a
    · exact Or.inr (h4 an han e)
    · exact Or.inl (by simp [e])

instance (g : Grafo) (a : Ident) : Decidable (g.cambiado a) :=
  decidable_of_iff _ (cambiadoB_iff g a)

theorem cargaCambio_esCambio (hu : Option Nat) :
    (Dicho.dato (Ancla.cargaCambio hu)).esCambio = true := by
  cases hu <;> simp [Dicho.esCambio, Ancla.cargaCambio]

/-- Notar un cambio en un nodo anclado lo deja cambiado. Ya no depende de la huella. -/
theorem notarCambio_deja_cambiado (g : Grafo)
    (b : ∀ h ∈ g.hechos, h.como ≠ .calculado → h.cuando < g.reloj) (au : Autor) (a : Ident)
    (hu : Option Nat) (an : Ancla) (hv : g.anclaVigente a = some an) (ha : a ∈ g.nodos) :
    (g.notarCambio au a hu).cambiado a := by
  have han := anclaVigente_some hv
  have hanc := (notarCambio_solo_observa g au a hu).2.2.1
  refine ⟨⟨an, by rw [hanc]; exact han.1, han.2⟩,
    ⟨.nodo a, au, .observado, g.reloj, .dato (Ancla.cargaCambio hu)⟩, ?_, rfl, rfl,
    cargaCambio_esCambio hu, ?_⟩
  · rw [notarCambio_eq g au a hu an hv ha]; simp
  · intro x hx _
    rw [hanc] at hx
    exact anclas_antes_de b x hx

/-- Limpiar lo calculado no cambia qué cambió afuera: sale de lo observado, y por eso se
    puede rehacer. -/
theorem limpiar_mismo_cambiado (g : Grafo) (a : Ident) :
    (g.paso .limpiarCalculados).cambiado a ↔ g.cambiado a := by
  have hv := paso_no_toca_anclas g .limpiarCalculados rfl
  simp only [Grafo.cambiado, hv]
  constructor
  · intro ⟨h0, f, hf, r⟩
    simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter] at hf
    exact ⟨h0, f, hf.1, r⟩
  · intro ⟨h0, f, hf, r⟩
    refine ⟨h0, f, ?_, r⟩
    simp [Grafo.paso, Grafo.limpio, Grafo.noCalculados, List.mem_filter, hf, r.2.1]

/-- Anclar de nuevo un nodo lo deja sin cambio pendiente: su ancla vigente pasa a ser
    posterior a todo cambio que se haya observado.

    DECISIÓN PENDIENTE (3 de `README.md`): esto dice que el nodo anclado deja de estar
    cambiado. No dice que quienes se apoyaban en él queden firmes sin que nadie los revise. -/
theorem reanclar_no_cambiado (g : Grafo)
    (b : ∀ h ∈ g.hechos, h.como ≠ .calculado → h.cuando < g.reloj) (au : Autor) (a : Ident)
    (donde contenido : String) (hu : Nat) (regla motivo : String) (ha : a ∈ g.nodos)
    (hau : au.esCalculo = false) :
    ¬ (g.reanclar au a donde contenido hu regla motivo).cambiado a := by
  intro ⟨_, f, hf, _, r2, r3, r4⟩
  have e := reanclar_eq g au a donde contenido hu regla motivo ha hau
  have hA : (⟨a, donde, contenido, hu, regla, g.reloj⟩ : Ancla) ∈
      (g.reanclar au a donde contenido hu regla motivo).anclas := by
    rw [e]
    exact mem_anclas.mpr ⟨⟨.nodo a, au, .observado, g.reloj,
      .dato (Ancla.cargaVisto donde contenido regla hu)⟩, by simp, Hecho.ancla?_visto _ _ _ _ _ _ _⟩
  have r5 := r4 _ hA rfl
  rw [e] at hf
  simp only [List.mem_cons] at hf
  rcases hf with rfl | rfl | hf
  · cases r2
  · simp [Dicho.esCambio, Ancla.cargaVisto] at r3
  · exact absurd r5 (Nat.lt_asymm (b f hf (by rw [r2]; simp)))

/-! ## Lo de Anclaje no depende del orden ni de los contadores -/

/-- Dos grafos que solo difieren en sus hechos calculados, en sus contadores, y en el orden y
    las repeticiones de sus listas. -/
structure Grafo.IgualSinCalculados (g g' : Grafo) : Prop where
  rels : ∀ r, r ∈ g.relaciones ↔ r ∈ g'.relaciones
  hechos : ∀ h : Hecho, h.como ≠ .calculado → (h ∈ g.hechos ↔ h ∈ g'.hechos)

theorem Grafo.IgualSinCalculados.symm {g g' : Grafo} (h : g.IgualSinCalculados g') :
    g'.IgualSinCalculados g :=
  ⟨fun r => (h.rels r).symm, fun x hx => (h.hechos x hx).symm⟩

theorem Grafo.IgualSinCalculados.trans {g g' g'' : Grafo} (h : g.IgualSinCalculados g')
    (h' : g'.IgualSinCalculados g'') : g.IgualSinCalculados g'' :=
  ⟨fun r => (h.rels r).trans (h'.rels r), fun x hx => (h.hechos x hx).trans (h'.hechos x hx)⟩

/-- Dos grafos con el mismo contenido son iguales sin lo calculado. Por aquí pasa todo lo que
    Sostén dice de un motor: lo que dice no depende del orden ni de los contadores. -/
theorem Grafo.Equiv.igualSinCalculados {g g' : Grafo} (e : g.MismoContenido g') :
    g.IgualSinCalculados g' := by
  refine ⟨fun r => ⟨fun hr => e.rels_ida r hr, fun hr => ?_⟩, fun x hx => ⟨fun hh => ?_, fun hh => ?_⟩⟩
  · obtain ⟨r0, h0, e0⟩ := e.rels_vuelta r hr
    rw [← e0]; exact h0
  · obtain ⟨x', hx', c⟩ := e.hechos_ida x hh
    rw [x.corresponde_id.unico c hx]; exact hx'
  · obtain ⟨x0, h0, c⟩ := e.hechos_vuelta x hh
    have hnc : x0.como ≠ .calculado := by rw [← c.como]; exact hx
    rw [← x0.corresponde_id.unico c hnc]; exact h0

theorem retirado_igual {g g' : Grafo} (h : g.IgualSinCalculados g') (s : Sujeto) :
    g.retirado s ↔ g'.retirado s := by
  constructor
  · intro ⟨f, hf, r1, r2, r3⟩
    exact ⟨f, (h.hechos f (by rw [r3]; simp)).mp hf, r1, r2, r3⟩
  · intro ⟨f, hf, r1, r2, r3⟩
    exact ⟨f, (h.hechos f (by rw [r3]; simp)).mpr hf, r1, r2, r3⟩

theorem anclas_igual {g g' : Grafo} (h : g.IgualSinCalculados g') (a : Ancla) :
    a ∈ g.anclas ↔ a ∈ g'.anclas := by
  simp only [mem_anclas]
  constructor
  · intro ⟨f, hf, e⟩
    exact ⟨f, (h.hechos f (by rw [(Hecho.ancla?_some e).2.1]; simp)).mp hf, e⟩
  · intro ⟨f, hf, e⟩
    exact ⟨f, (h.hechos f (by rw [(Hecho.ancla?_some e).2.1]; simp)).mpr hf, e⟩

theorem cambiado_de {g g' : Grafo} (h : g.IgualSinCalculados g') (a : Ident)
    (hm : g.cambiado a) : g'.cambiado a := by
  obtain ⟨⟨an, han, e⟩, f, hf, r1, r2, r3, r4⟩ := hm
  exact ⟨⟨an, (anclas_igual h an).mp han, e⟩, f, (h.hechos f (by rw [r2]; simp)).mp hf, r1, r2,
    r3, fun x hx => r4 x ((anclas_igual h x).mpr hx)⟩

/-- Las anclas de dos grafos con el mismo contenido son las mismas. -/
theorem Grafo.Equiv.anclas {g g' : Grafo} (e : g.MismoContenido g') (a : Ancla) :
    a ∈ g.anclas ↔ a ∈ g'.anclas :=
  anclas_igual e.igualSinCalculados a

/-- Un ancla estrictamente más nueva que las demás de su nodo es la vigente, esté donde esté
    en la lista. -/
theorem anclaVigente_estricta {g : Grafo} {a : Ancla} (ha : a ∈ g.anclas)
    (hmax : ∀ b ∈ g.anclas, b.nodo = a.nodo → b ≠ a → b.cuando < a.cuando) :
    g.anclaVigente a.nodo = some a := by
  apply masNueva_estricta
  · simp [List.mem_filter, ha]
  · intro b hb hne
    simp [List.mem_filter] at hb
    exact hmax b hb.1 hb.2 hne

/-- Las anclas después de anclar: la nueva, y las de antes. -/
theorem anclar_anclas (g : Grafo) (au : Autor) (donde contenido : String) (hu : Nat)
    (regla : String) (hau : au.esCalculo = false) :
    (g.anclar au donde contenido hu regla).anclas =
      ⟨g.siguiente, donde, contenido, hu, regla, g.reloj + 1⟩ :: g.anclas := by
  rw [anclar_eq g au donde contenido hu regla hau]
  simp [Grafo.anclas, List.filterMap_cons, Hecho.ancla?, Ancla.cargaVisto]

/-- Las anclas después de anclar de nuevo: la nueva, y las de antes. -/
theorem reanclar_anclas (g : Grafo) (au : Autor) (n : Ident) (donde contenido : String)
    (hu : Nat) (regla motivo : String) (hn : n ∈ g.nodos) (hau : au.esCalculo = false) :
    (g.reanclar au n donde contenido hu regla motivo).anclas =
      ⟨n, donde, contenido, hu, regla, g.reloj⟩ :: g.anclas := by
  rw [reanclar_eq g au n donde contenido hu regla motivo hn hau]
  simp [Grafo.anclas, List.filterMap_cons, Hecho.ancla?, Ancla.cargaVisto]

end SldbSpec
