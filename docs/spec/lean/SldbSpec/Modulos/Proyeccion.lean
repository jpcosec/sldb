/-
  Contrato del módulo Proyección.

  `docs/spec/mecanismos/modulos.md`: "Saca nodos hacia afuera con reglas dichas, y escribe un
  cambio sobre la versión que se vio. Entrega: proyectar; editar; decir qué conserva una
  proyección. No decide si un cambio se permite."

  Lo general ya está y aquí no se repite:
  - `SldbSpec/P2_Proyeccion.lean`: qué es una proyección (`Proyeccion`), qué dice que conserva
    (`conserva`, `perdida`), qué cumple (`Comprobable`, `Total`) y la proyección por la
    estructura original (`ProyeccionOriginal`, `Devuelve`).
  - `SldbSpec/Nivel2_Edicion.lean`: `fusionar`, y `Grafo.pedir`, que es quien decide si un
    cambio se permite. Proyección no lo decide.

  Lo que este archivo agrega:
  - el módulo proyecta con la proyección que le dan, sin poner ni quitar nada;
  - sacar un nodo anclado da lo que se vio, y con eso un documento anclado como una sola parte
    vuelve tal como estaba (`ProyeccionOriginal.Devuelve`);
  - editar: une "la versión que se vio" con lo que el ancla guardó, que era lo que
    `Nivel2_Edicion.lean` dejó abierto ("nada une `base` con lo que el ancla vio").

  Proyección no escribe en el grafo ni en el disco. Entrega qué texto escribir en qué fuente
  y la operación que Grafo aplica. Escribir en el disco es de Puertos; por eso Proyección
  depende también de Puertos, aunque `modulos.md` no lo lista.

  Qué se fijó con el coordinador (2026-11-30), sobre editar:
  - Se lee la fuente de ahora y se busca la parte por la dirección del ancla vigente.
  - Si el contenido exacto de la parte es el que el ancla vio, se escribe la fuente de ahora
    con solo esa parte cambiada. Lo demás queda byte a byte como está ahora.
  - Si no es el que se vio, o la parte no está, hay choque, se muestran las dos versiones y
    no se escribe nada. También si otro solo reformateó la parte: escribir encima borraría
    su cambio en silencio.
  - Editar entrega además un "anclar de nuevo" con el autor de la edición y motivo
    "edición", para que el nodo no quede como cambiado afuera por su propia edición.

  DECISIÓN PENDIENTE (11 de `docs/spec/lean/README.md`): qué tan exacta es la proyección
  original. Este contrato está escrito byte a byte.

  DECISIÓN PENDIENTE (JP): cómo queda adentro la estructura de un documento anclado entero,
  con sus partes. Las dos salidas están en `Modulos/Arboles.lean`. `ProyeccionOriginal.Devuelve`
  no depende de cuál se tome. Aquí solo se prueba el caso que no la necesita: el documento
  anclado como una sola parte.
-/
import SldbSpec.P2_Proyeccion
import SldbSpec.Nivel2_Edicion
import SldbSpec.Modulos.Grafo
import SldbSpec.Modulos.Arboles
import SldbSpec.Modulos.Anclaje

namespace SldbSpec

/-- Lo que contesta editar. -/
inductive Edicion where
  /-- Escribir este texto entero en esta fuente, y aplicar esta operación en el grafo. -/
  | escribir (fuente texto : String) (op : Op)
  /-- Lo de afuera no es lo que se vio. Trae lo que se quería escribir y lo que hay ahora
      (`none`: la parte ya no está). No se escribe nada. "Si tocó la misma, hay un choque, y
      se muestra." -/
  | choque (mio : String) (ahora : Option String)
  /-- No se pudo mirar afuera, o el nodo no tiene ancla. -/
  | noSePudo

/-- Ubicar la parte de un "dónde" en la fuente de ahora: la fuente, su árbol y la parte. Es la
    misma búsqueda que `hallar`, y entrega además por dónde escribir. -/
def ubicar {A P D : Type} (arb : ModuloArboles A P D) (e : Entorno D) (af : Afuera)
    (donde : String) : Option (String × A × P) :=
  match e.lugar donde with
  | none => none
  | some (f, d) =>
    match af f with
    | .fallo => none
    | .noEsta => none
    | .texto t =>
      match arb.resolver (arb.leer t) d with
      | [p] => some (f, arb.leer t, p)
      | _ => none

/-- Lo que `ubicar` encuentra es lo que `hallar` ve. -/
theorem ubicar_hallar {A P D : Type} (arb : ModuloArboles A P D) (e : Entorno D) (af : Afuera)
    (donde f : String) (a : A) (p : P) (h : ubicar arb e af donde = some (f, a, p)) :
    hallar arb e af donde = .una (arb.contenido a p) := by
  unfold ubicar at h
  unfold hallar
  cases hl : e.lugar donde with
  | none => simp [hl] at h
  | some fd =>
    obtain ⟨f', d⟩ := fd
    simp only [hl] at h ⊢
    cases ht : af f' with
    | fallo => simp [ht] at h
    | noEsta => simp [ht] at h
    | texto t =>
      simp only [ht] at h ⊢
      cases hres : arb.resolver (arb.leer t) d with
      | nil => simp [hres] at h
      | cons q qs =>
        cases qs with
        | nil =>
          simp only [hres, Option.some.injEq, Prod.mk.injEq] at h ⊢
          obtain ⟨_, rfl, rfl⟩ := h
          rfl
        | cons q' qs' => simp [hres] at h

/-- Lo ubicado sale de leer la fuente de ahora, y es una parte de ese árbol. -/
theorem ubicar_lee {A P D : Type} (arb : ModuloArboles A P D) (harb : arb.Cumple)
    (e : Entorno D) (af : Afuera) (donde f : String) (a : A) (p : P)
    (h : ubicar arb e af donde = some (f, a, p)) :
    ∃ t, af f = .texto t ∧ a = arb.leer t ∧ arb.Parte (arb.leer t) p := by
  unfold ubicar at h
  cases hl : e.lugar donde with
  | none => simp [hl] at h
  | some fd =>
    obtain ⟨f', d⟩ := fd
    simp only [hl] at h
    cases ht : af f' with
    | fallo => simp [ht] at h
    | noEsta => simp [ht] at h
    | texto t =>
      simp only [ht] at h
      cases hres : arb.resolver (arb.leer t) d with
      | nil => simp [hres] at h
      | cons q qs =>
        cases qs with
        | nil =>
          simp only [hres, Option.some.injEq, Prod.mk.injEq] at h
          obtain ⟨rfl, rfl, rfl⟩ := h
          exact ⟨t, ht, rfl, harb.resolver_da_partes t d _ (by rw [hres]; simp)⟩
        | cons q' qs' => simp [hres] at h

/-- Una implementación del módulo Proyección. -/
structure ModuloProyeccion where
  /-- Proyectar: sacar el grafo con una proyección. Qué conserva y cuánto pierde lo dice la
      proyección (`Proyeccion.conserva`, `Proyeccion.perdida`). -/
  proyectar : {T : Type} → Proyeccion T → Grafo → T
  /-- Sacar un nodo anclado por donde entró: lo que se vio de su parte. -/
  sacar : Grafo → Ident → Option String
  /-- Editar: el afuera de ahora, el grafo, quién edita, qué nodo y el contenido nuevo. -/
  editar : Afuera → Grafo → Autor → Ident → String → Edicion

namespace ModuloProyeccion

variable {A P D : Type}

/-- La operación que acompaña a una escritura: anclar de nuevo el mismo nodo, en el mismo
    dónde y con la misma regla, con el contenido que se escribió.

    ABIERTO: el contenido del ancla nueva es el que se escribió, no uno que se volvió a leer.
    Si al leer de nuevo la fuente la dirección nombra otra cosa, lo dirá el próximo
    comprobar. Árboles no promete que una dirección siga nombrando la misma parte después de
    cambiarle el contenido: eso es de cada lenguaje. -/
def reanclaje (e : Entorno D) (au : Autor) (n : Ident) (an : Ancla) (r : String → String)
    (nuevo : String) : Op :=
  .suma (.reanclar au n an.donde nuevo (e.resumen (r nuevo)) an.regla "edición")

/-- El contrato, sobre una implementación de Árboles y un entorno. -/
structure Cumple (m : ModuloProyeccion) (arb : ModuloArboles A P D) (e : Entorno D) :
    Prop where
  /-- "Con reglas dichas": lo que sale es lo que la proyección dice, sin más. Descarta al
      módulo que tira o arregla el texto por su cuenta. -/
  proyecta_lo_dicho : ∀ (T : Type) (p : Proyeccion T) (g : Grafo), m.proyectar p g = p.salir g
  /-- Sacar un nodo da el contenido que guardó su ancla vigente. Descarta al que devuelve
      otra cosa que lo que entró. -/
  saca_lo_visto : ∀ g n, m.sacar g n = (g.anclaVigente n).map (·.contenido)
  /-- Sin ancla no hay por dónde escribir. -/
  sin_ancla : ∀ af g au n nuevo, g.anclaVigente n = none →
    m.editar af g au n nuevo = .noSePudo
  /-- "Un cambio se aplica sobre la versión que se vio." Si la parte dice hoy lo que el ancla
      vio, se escribe la fuente de ahora con solo esa parte cambiada, y sale el anclar de
      nuevo. Descarta al que no escribe, al que escribe sobre la versión vieja de la fuente
      y al que deja el nodo sin anclar de nuevo. -/
  escribe_sobre_lo_visto : ∀ af g au n nuevo an f a p r, g.anclaVigente n = some an →
    ubicar arb e af an.donde = some (f, a, p) → arb.contenido a p = an.contenido →
    e.reglas an.regla = some r →
    m.editar af g au n nuevo = .escribir f (arb.reemplazar a p nuevo) (reanclaje e au n an r nuevo)
  /-- "Si tocó la misma, hay un choque, y se muestra." Se compara el contenido exacto, no lo
      que la regla observa. Descarta al que pisa lo que otro escribió. -/
  choca_si_cambio : ∀ af g au n nuevo an f a p, g.anclaVigente n = some an →
    ubicar arb e af an.donde = some (f, a, p) → arb.contenido a p ≠ an.contenido →
    m.editar af g au n nuevo = .choque nuevo (some (arb.contenido a p))
  /-- Si la parte ya no está, también es choque. Descarta al que la crea de nuevo en
      silencio. -/
  choca_si_falta : ∀ af g au n nuevo an, g.anclaVigente n = some an →
    hallar arb e af an.donde = .ninguna → m.editar af g au n nuevo = .choque nuevo none
  /-- Si no se pudo mirar, no se escribe. -/
  no_escribe_a_ciegas : ∀ af g au n nuevo an, g.anclaVigente n = some an →
    hallar arb e af an.donde = .noSePudo → m.editar af g au n nuevo = .noSePudo
  /-- Sin la regla no se puede hacer la huella del anclar de nuevo: no se escribe. -/
  sin_regla : ∀ af g au n nuevo an f a p, g.anclaVigente n = some an →
    ubicar arb e af an.donde = some (f, a, p) → arb.contenido a p = an.contenido →
    e.reglas an.regla = none → m.editar af g au n nuevo = .noSePudo

/-! ## Proyectar -/

/-- Lo que el módulo saca con una proyección comprobable alcanza para recuperar lo que la
    proyección dijo que conservaba. -/
theorem proyectado_se_recupera (m : ModuloProyeccion) (arb : ModuloArboles A P D)
    (e : Entorno D) (h : m.Cumple arb e) {T : Type} (p : Proyeccion T) (hp : p.Comprobable)
    (g : Grafo) : p.leer (m.proyectar p g) = p.conserva g := by
  rw [h.proyecta_lo_dicho, hp.se_recupera]

/-- El módulo que tira el texto no cumple: si saca lo mismo para dos grafos de los que la
    proyección conserva cosas distintas. Es el caso del concilio, a nivel del módulo. -/
theorem proyectar_tirando_no_cumple (m : ModuloProyeccion) (arb : ModuloArboles A P D)
    (e : Entorno D) {T : Type} (p : Proyeccion T) (hp : p.Comprobable) (g g' : Grafo)
    (hd : p.conserva g ≠ p.conserva g') (hm : m.proyectar p g = m.proyectar p g') :
    ¬ m.Cumple arb e := by
  intro h
  rw [h.proyecta_lo_dicho, h.proyecta_lo_dicho] at hm
  exact hd (mismo_texto_mismo_conservado p hp g g' hm)

/-! ## La proyección original de un documento anclado como una sola parte -/

/-- Entrar un documento como una sola parte (un anclaje, un nodo) y sacarlo por ahí. Quién
    ancla, dónde, con qué regla y cómo se hace la huella llegan de afuera. -/
def originalDeUnaParte (m : ModuloProyeccion) (au : Autor) (donde regla : String)
    (huella : String → Nat) : ProyeccionOriginal String :=
  { entrar := fun d g => (g.paso (.suma (.anclar au donde d (huella d) regla)), g.siguiente)
    salir := m.sacar }

/-- "Esa devuelve el documento tal como estaba": igualdad de textos, sin normalizar. -/
theorem originalDeUnaParte_devuelve (m : ModuloProyeccion) (arb : ModuloArboles A P D)
    (e : Entorno D) (h : m.Cumple arb e) (au : Autor) (donde regla : String)
    (huella : String → Nat) (hau : au.esCalculo = false) :
    (originalDeUnaParte m au donde regla huella).Devuelve := by
  intro d g
  have ha := anclar_un_nodo g au donde d (huella d) regla hau
  simp only [originalDeUnaParte, h.saca_lo_visto]
  rw [ha.2.2]
  rfl

/-! ## Editar -/

/-- Lo que se escribe es la fuente de ahora con solo esa parte cambiada: lo de antes y lo de
    después de la parte quedan como están hoy, no como estaban cuando se ancló. Así se
    conserva lo que otro tocó en otra parte. -/
theorem editar_conserva_lo_ajeno (m : ModuloProyeccion) (arb : ModuloArboles A P D)
    (harb : arb.Cumple) (e : Entorno D) (h : m.Cumple arb e) (af : Afuera) (g : Grafo)
    (au : Autor) (n : Ident) (nuevo : String) (an : Ancla) (f : String) (a : A) (p : P)
    (r : String → String) (hv : g.anclaVigente n = some an)
    (hu : ubicar arb e af an.donde = some (f, a, p))
    (hc : arb.contenido a p = an.contenido) (hr : e.reglas an.regla = some r) :
    ∃ ahora pre post op, af f = .texto ahora ∧ ahora = pre ++ an.contenido ++ post ∧
      m.editar af g au n nuevo = .escribir f (pre ++ nuevo ++ post) op := by
  obtain ⟨t, ht, rfl, hp⟩ := ubicar_lee arb harb e af _ f a p hu
  refine ⟨t, (arb.contexto (arb.leer t) p).1, (arb.contexto (arb.leer t) p).2, _, ht, ?_,
    h.escribe_sobre_lo_visto af g au n nuevo an f _ p r hv hu hc hr⟩
  rw [← hc]
  exact ModuloArboles.en_su_lugar arb harb t p hp

/-- Editar sin cambiar nada escribe la fuente tal como está. -/
theorem editar_lo_mismo_no_toca (m : ModuloProyeccion) (arb : ModuloArboles A P D)
    (harb : arb.Cumple) (e : Entorno D) (h : m.Cumple arb e) (af : Afuera) (g : Grafo)
    (au : Autor) (n : Ident) (an : Ancla) (f : String) (a : A) (p : P)
    (r : String → String) (hv : g.anclaVigente n = some an)
    (hu : ubicar arb e af an.donde = some (f, a, p))
    (hc : arb.contenido a p = an.contenido) (hr : e.reglas an.regla = some r) :
    ∃ ahora op, af f = .texto ahora ∧
      m.editar af g au n an.contenido = .escribir f ahora op := by
  obtain ⟨t, pre, post, op, ht, he, hed⟩ :=
    editar_conserva_lo_ajeno m arb harb e h af g au n an.contenido an f a p r hv hu hc hr
  exact ⟨t, op, ht, by rw [hed, ← he]⟩

/-- Después de aplicar la operación que editar entrega, el nodo es el mismo, su ancla vigente
    guarda el contenido nuevo, y queda dicho quién editó. -/
theorem editar_reancla (e : Entorno D) (g : Grafo) (au : Autor) (n : Ident) (an : Ancla)
    (r : String → String) (nuevo : String) (hn : n ∈ g.nodos) (hau : au.esCalculo = false) :
    let g' := g.paso (reanclaje e au n an r nuevo)
    g'.nodos = g.nodos ∧
    (g'.anclaVigente n).map (·.contenido) = some nuevo ∧
    (⟨.nodo n, au, .declarado, g.reloj, .reanclado "edición"⟩ : Hecho) ∈ g'.hechos := by
  have hx := reanclar_mismo_nodo g au n an.donde nuevo (e.resumen (r nuevo)) an.regla
    "edición" hn hau
  exact ⟨hx.1, by simp only [reanclaje]; rw [hx.2.1]; rfl, hx.2.2⟩

/-! ## Editar y `fusionar`

La parte que se edita, vista como una sola clave: la base es lo que el ancla vio, lo mío es el
contenido nuevo y lo suyo es lo que hay ahora. Esto une `base` con el ancla. -/

/-- Donde `fusionar` muestra un choque, editar también, y no escribe. -/
theorem choque_de_fusion_es_choque (m : ModuloProyeccion) (arb : ModuloArboles A P D)
    (e : Entorno D) (h : m.Cumple arb e) (af : Afuera) (g : Grafo) (au : Autor) (n : Ident)
    (nuevo : String) (an : Ancla) (f : String) (a : A) (p : P)
    (hv : g.anclaVigente n = some an) (hu : ubicar arb e af an.donde = some (f, a, p))
    (x y : String)
    (hf : fusionar (fun _ : Unit => an.contenido) (fun _ => nuevo)
      (fun _ => arb.contenido a p) () = .choque x y) :
    m.editar af g au n nuevo = .choque nuevo (some (arb.contenido a p)) := by
  apply h.choca_si_cambio af g au n nuevo an f a p hv hu
  intro hc
  rw [fusion_conserva_lo_mio _ _ _ () hc] at hf
  cases hf

/-- Donde editar escribe, `fusionar` deja lo mío: lo escrito en la parte es lo que la fusión
    dice. -/
theorem escribir_es_lo_de_fusion (m : ModuloProyeccion) (arb : ModuloArboles A P D)
    (e : Entorno D) (h : m.Cumple arb e) (af : Afuera) (g : Grafo) (au : Autor) (n : Ident)
    (nuevo : String) (an : Ancla) (f : String) (a : A) (p : P)
    (hv : g.anclaVigente n = some an) (hu : ubicar arb e af an.donde = some (f, a, p))
    (texto : String) (op : Op) (he : m.editar af g au n nuevo = .escribir f texto op) :
    fusionar (fun _ : Unit => an.contenido) (fun _ => nuevo)
      (fun _ => arb.contenido a p) () = .queda nuevo := by
  apply fusion_conserva_lo_mio
  show arb.contenido a p = an.contenido
  apply Decidable.byContradiction
  intro hc
  rw [h.choca_si_cambio af g au n nuevo an f a p hv hu hc] at he
  cases he

/-!
DECISIÓN PENDIENTE: editar es más duro que `fusionar` en dos casos, y los dos salen de la
regla "si no es lo que se vio, choque":
- lo de afuera cambió y mi edición no cambia nada: `fusionar` deja lo del otro; editar choca;
- los dos dejamos lo mismo: `fusionar` no choca (decisión pendiente 9 de
  `docs/spec/lean/README.md`); editar choca.
-/

/-! ## Implementaciones tramposas que el contrato descarta -/

/-- El que pisa: si escribe cuando la parte ya no dice lo que se vio, no cumple. -/
theorem pisar_no_cumple (m : ModuloProyeccion) (arb : ModuloArboles A P D) (e : Entorno D)
    (af : Afuera) (g : Grafo) (au : Autor) (n : Ident) (nuevo : String) (an : Ancla)
    (f : String) (a : A) (p : P) (hv : g.anclaVigente n = some an)
    (hu : ubicar arb e af an.donde = some (f, a, p))
    (hc : arb.contenido a p ≠ an.contenido) (f' texto : String) (op : Op)
    (he : m.editar af g au n nuevo = .escribir f' texto op) : ¬ m.Cumple arb e := by
  intro h
  rw [h.choca_si_cambio af g au n nuevo an f a p hv hu hc] at he
  cases he

/-- El que no escribe: si nunca entrega una escritura, no cumple en cuanto la parte dice lo
    que se vio. -/
theorem no_escribir_no_cumple (m : ModuloProyeccion) (arb : ModuloArboles A P D)
    (e : Entorno D) (hm : ∀ af g au n nuevo f texto op,
      m.editar af g au n nuevo ≠ .escribir f texto op)
    (af : Afuera) (g : Grafo) (au : Autor) (n : Ident) (nuevo : String) (an : Ancla)
    (f : String) (a : A) (p : P) (r : String → String) (hv : g.anclaVigente n = some an)
    (hu : ubicar arb e af an.donde = some (f, a, p))
    (hc : arb.contenido a p = an.contenido) (hr : e.reglas an.regla = some r) :
    ¬ m.Cumple arb e :=
  fun h => hm af g au n nuevo _ _ _ (h.escribe_sobre_lo_visto af g au n nuevo an f a p r hv hu hc hr)

/-- El que escribe sobre la versión vieja: si lo que escribe no lleva lo que hoy hay antes y
    después de la parte, no cumple. Aquí, con la fuente de ahora distinta de lo escrito al
    editar sin cambios. -/
theorem escribir_lo_viejo_no_cumple (m : ModuloProyeccion) (arb : ModuloArboles A P D)
    (harb : arb.Cumple) (e : Entorno D) (af : Afuera) (g : Grafo) (au : Autor) (n : Ident)
    (an : Ancla) (f : String) (a : A) (p : P) (r : String → String)
    (hv : g.anclaVigente n = some an) (hu : ubicar arb e af an.donde = some (f, a, p))
    (hc : arb.contenido a p = an.contenido) (hr : e.reglas an.regla = some r)
    (ahora viejo : String) (op : Op) (ht : af f = .texto ahora) (hd : viejo ≠ ahora)
    (he : m.editar af g au n an.contenido = .escribir f viejo op) : ¬ m.Cumple arb e := by
  intro h
  obtain ⟨t, op', ht', he'⟩ :=
    editar_lo_mismo_no_toca m arb harb e h af g au n an f a p r hv hu hc hr
  rw [ht] at ht'
  cases ht'
  rw [he] at he'
  injection he' with _ hx _
  exact hd hx

/-! ## El contrato se puede cumplir -/

/-- La implementación de referencia, sobre cualquier Árboles. -/
def referencia (arb : ModuloArboles A P D) (e : Entorno D) :
    ModuloProyeccion :=
  { proyectar := fun p g => p.salir g
    sacar := fun g n => (g.anclaVigente n).map (·.contenido)
    editar := fun af g au n nuevo =>
      match g.anclaVigente n with
      | none => .noSePudo
      | some an =>
        match ubicar arb e af an.donde with
        | some (f, a, p) =>
          if arb.contenido a p = an.contenido then
            match e.reglas an.regla with
            | some r => .escribir f (arb.reemplazar a p nuevo) (reanclaje e au n an r nuevo)
            | none => .noSePudo
          else .choque nuevo (some (arb.contenido a p))
        | none =>
          match hallar arb e af an.donde with
          | .ninguna => .choque nuevo none
          | _ => .noSePudo }

theorem referencia_cumple (arb : ModuloArboles A P D) (e : Entorno D) :
    (referencia arb e).Cumple arb e :=
  { proyecta_lo_dicho := fun _ _ _ => rfl
    saca_lo_visto := fun _ _ => rfl
    sin_ancla := fun af g au n nuevo hv => by simp [referencia, hv]
    escribe_sobre_lo_visto := fun af g au n nuevo an f a p r hv hu hc hr => by
      simp [referencia, hv, hu, hc, hr]
    choca_si_cambio := fun af g au n nuevo an f a p hv hu hc => by
      simp [referencia, hv, hu, hc]
    choca_si_falta := fun af g au n nuevo an hv hh => by
      cases hu : ubicar arb e af an.donde with
      | some x =>
        obtain ⟨f, a, p⟩ := x
        rw [ubicar_hallar arb e af _ f a p hu] at hh
        cases hh
      | none => simp [referencia, hv, hu, hh]
    no_escribe_a_ciegas := fun af g au n nuevo an hv hh => by
      cases hu : ubicar arb e af an.donde with
      | some x =>
        obtain ⟨f, a, p⟩ := x
        rw [ubicar_hallar arb e af _ f a p hu] at hh
        cases hh
      | none => simp [referencia, hv, hu, hh]
    sin_regla := fun af g au n nuevo an f a p hv hu hc hr => by
      simp [referencia, hv, hu, hc, hr] }

/-!
## Abierto

- **La estructura de un documento anclado entero** (decisión pendiente, arriba). Sin ella no
  se prueba "se lo recupera entero o por secciones" para un documento con partes.
- **Partes que otro insertó, borró o cambió de orden.** `fusionar` supone las mismas claves.
  Aquí la clave es una sola: la dirección del ancla. Si otro insertó algo antes y la
  dirección es por posición, editar ve otra cosa en ese lugar y choca.
- **Cómo se resuelve un choque.**
- **Que el archivo y el grafo cambien juntos.** Editar entrega las dos cosas; no promete
  que las dos se apliquen.
- **Una proyección total a texto.** `Proyeccion.Total` solo tiene de ejemplo la identidad.
- **La unidad de pérdida** (decisión pendiente 23).
- **Proyectar con pérdida y editar por ahí** (`ProyeccionEditable`): este módulo solo edita
  por la parte anclada.
-/

end ModuloProyeccion

end SldbSpec
