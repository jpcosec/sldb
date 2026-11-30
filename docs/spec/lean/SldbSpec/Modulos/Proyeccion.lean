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

  Editar aplica lo que decide en el grafo: si escribe, deja el nodo anclado de nuevo. Termina
  con un reporte (se hizo, o no se hizo con un aviso que dice por qué): un choque, no poder
  mirar, un nodo sin ancla y un autor que es un cálculo son "no se hizo".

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
import SldbSpec.Modulos.Puertos

namespace SldbSpec

/-- Lo que editar decide. "No se pudo" no tiene una respuesta propia: va en el reporte, como
    "no se hizo" con su aviso. -/
inductive Edicion where
  /-- Escribir este texto entero en esta fuente. -/
  | escribir (fuente texto : String)
  /-- Lo de afuera no es lo que se vio. Trae lo que se quería escribir y lo que hay ahora
      (`none`: la parte ya no está). No se escribe nada. "Si tocó la misma, hay un choque, y
      se muestra." -/
  | choque (mio : String) (ahora : Option String)
  /-- Nada que escribir ni que mostrar: el reporte dice por qué. -/
  | nada
  deriving DecidableEq, Repr

/-- Ubicar la parte de un "dónde" en la fuente de ahora: la fuente, su árbol y la parte. Es la
    misma búsqueda que `hallar`, y entrega además por dónde escribir. -/
def ubicar {A P D : Type} (arb : ModuloArboles A P D) (af : Afuera)
    (donde : String) : Option (String × A × P) :=
  match arb.lugar donde with
  | none => none
  | some (f, d) =>
    match af f with
    | .noPude _ => none
    | .noHay => none
    | .hay t =>
      match arb.resolver (arb.leer t) d with
      | [p] => some (f, arb.leer t, p)
      | _ => none

/-- Lo que `ubicar` encuentra es lo que `hallar` ve. -/
theorem ubicar_hallar {A P D : Type} (arb : ModuloArboles A P D) (af : Afuera)
    (donde f : String) (a : A) (p : P) (h : ubicar arb af donde = some (f, a, p)) :
    hallar arb af donde = .hay (arb.contenido a p) := by
  unfold ubicar at h
  unfold hallar
  cases hl : arb.lugar donde with
  | none => simp [hl] at h
  | some fd =>
    obtain ⟨f', d⟩ := fd
    simp only [hl] at h ⊢
    cases ht : af f' with
    | noPude mo => simp [ht] at h
    | noHay => simp [ht] at h
    | hay t =>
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

/-- Y al revés: si `hallar` ve una parte, `ubicar` la encuentra. -/
theorem hallar_ubicar {A P D : Type} (arb : ModuloArboles A P D) (af : Afuera)
    (donde c : String) (h : hallar arb af donde = .hay c) :
    ∃ f a p, ubicar arb af donde = some (f, a, p) := by
  obtain ⟨f, d, t, p, hl, ht, hres, _⟩ := hallar_hay arb af donde c h
  exact ⟨f, arb.leer t, p, by simp [ubicar, hl, ht, hres]⟩

/-- Lo ubicado sale de leer la fuente de ahora, y es una parte de ese árbol. -/
theorem ubicar_lee {A P D : Type} (arb : ModuloArboles A P D) (harb : arb.Cumple)
    (af : Afuera) (donde f : String) (a : A) (p : P)
    (h : ubicar arb af donde = some (f, a, p)) :
    ∃ t, af f = .hay t ∧ a = arb.leer t ∧ arb.Parte (arb.leer t) p := by
  unfold ubicar at h
  cases hl : arb.lugar donde with
  | none => simp [hl] at h
  | some fd =>
    obtain ⟨f', d⟩ := fd
    simp only [hl] at h
    cases ht : af f' with
    | noPude mo => simp [ht] at h
    | noHay => simp [ht] at h
    | hay t =>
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

/-- Una implementación del módulo Proyección sobre un estado `S`. -/
structure ModuloProyeccion (W S : Type) where
  /-- Proyectar: sacar el grafo con una proyección. Qué conserva y cuánto pierde lo dice la
      proyección (`Proyeccion.conserva`, `Proyeccion.perdida`). -/
  proyectar : {T : Type} → Proyeccion T → Grafo → T
  /-- Sacar un nodo anclado por donde entró: lo que se vio de su parte. -/
  sacar : S → Ident → Option String
  /-- Editar: el afuera de ahora, el estado, quién edita, qué nodo y el contenido nuevo.
      Entrega el estado (con el nodo anclado de nuevo, si se escribe), qué decidió y el
      reporte. -/
  editar : W → S → Autor → Ident → String → W × S × Edicion × Reporte

namespace ModuloProyeccion

variable {W S A P D : Type}

/-- Antes de escribir, editar verifica: en el texto que va a escribir, la dirección del ancla
    nombra una sola parte y su contenido es el nuevo. Árboles no promete que una dirección
    siga nombrando la misma parte después de cambiarle el contenido (eso es de cada lenguaje).
    Sin esta verificación se podía escribir y que el próximo comprobar no dijera "igual". -/
def verifica (arb : ModuloArboles A P D) (donde texto nuevo : String) : Bool :=
  match arb.lugar donde with
  | none => false
  | some (_, d) =>
    match arb.resolver (arb.leer texto) d with
    | [q] => decide (arb.contenido (arb.leer texto) q = nuevo)
    | _ => false

/-- Editar no escribió: decidió `ed`, el disco se ve igual, lo que se ve del grafo queda igual
    y el reporte dice "no se hizo". -/
def NoEscribe (Dk : PuertoDisco W) (G : ModuloGrafo S) (w : W) (s : S)
    (x : W × S × Edicion × Reporte) (ed : Edicion) : Prop :=
  Dk.ver x.1 = Dk.ver w ∧ x.2.2.1 = ed ∧ G.ver x.2.1 = G.ver s ∧ x.2.2.2.resultado = .noSeHizo

/-- El contrato. Da por cumplidos el puerto de disco (leer y escribir una fuente), Grafo y
    Árboles, y recibe las reglas de lectura y la huella, que es de Anclaje. -/
structure Cumple (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) : Prop where
  /-- "Con reglas dichas": lo que sale es lo que la proyección dice, sin más. Descarta al
      módulo que tira o arregla el texto por su cuenta. -/
  proyecta_lo_dicho : ∀ (T : Type) (p : Proyeccion T) (g : Grafo), m.proyectar p g = p.salir g
  /-- Sacar un nodo da el contenido que guardó su ancla vigente. Descarta al que devuelve
      otra cosa que lo que entró. -/
  saca_lo_visto : ∀ s n, m.sacar s n = ((G.ver s).anclaVigente n).map (·.contenido)
  /-- Un cálculo no edita: anclar de nuevo no lo acepta, y escribir sin anclar de nuevo
      dejaría el nodo como cambiado por su propia edición. -/
  calculo_no_edita : ∀ w s au n nuevo, au.esCalculo = true →
    NoEscribe Dk G w s (m.editar w s au n nuevo) .nada
  /-- Sin ancla no hay por dónde escribir. -/
  sin_ancla : ∀ w s au n nuevo, (G.ver s).anclaVigente n = none →
    NoEscribe Dk G w s (m.editar w s au n nuevo) .nada
  /-- "Un cambio se aplica sobre la versión que se vio." Si la parte dice hoy lo que el ancla
      vio, se escribe la fuente de ahora con solo esa parte cambiada, y el nodo queda anclado
      de nuevo con el contenido que se escribió. Descarta al que no escribe, al que escribe
      sobre la versión vieja de la fuente y al que deja el nodo sin anclar de nuevo. -/
  escribe_sobre_lo_visto : ∀ w s au n nuevo an f a p r, au.esCalculo = false →
    (G.ver s).anclaVigente n = some an →
    ubicar arb (Dk.leer w) an.donde = some (f, a, p) → arb.contenido a p = an.contenido →
    e.reglas an.regla = some r →
    verifica arb an.donde (arb.reemplazar a p nuevo) nuevo = true →
    (Dk.escribir w f (arb.reemplazar a p nuevo)).2 = .listo →
    (m.editar w s au n nuevo).1 = (Dk.escribir w f (arb.reemplazar a p nuevo)).1 ∧
    (m.editar w s au n nuevo).2.2.1 = .escribir f (arb.reemplazar a p nuevo) ∧
    G.Deja s (m.editar w s au n nuevo).2.1
      (fun g => g.reanclar au n an.donde nuevo (res (r nuevo)) an.regla "edición") ∧
    (m.editar w s au n nuevo).2.2.2.resultado = .seHizo
  /-- Si el puerto de disco contesta "no pude", no se escribió: el grafo no cambia. El archivo
      y el grafo cambian juntos o no cambia ninguno. -/
  puerto_no_pudo : ∀ w s au n nuevo an f a p r mo, au.esCalculo = false →
    (G.ver s).anclaVigente n = some an →
    ubicar arb (Dk.leer w) an.donde = some (f, a, p) → arb.contenido a p = an.contenido →
    e.reglas an.regla = some r →
    verifica arb an.donde (arb.reemplazar a p nuevo) nuevo = true →
    (Dk.escribir w f (arb.reemplazar a p nuevo)).2 = .noPude mo →
    NoEscribe Dk G w s (m.editar w s au n nuevo) .nada
  /-- Si en el texto que se iba a escribir la dirección del ancla ya no nombra la parte con el
      contenido nuevo, no se escribe. -/
  no_verifica : ∀ w s au n nuevo an f a p r, au.esCalculo = false →
    (G.ver s).anclaVigente n = some an →
    ubicar arb (Dk.leer w) an.donde = some (f, a, p) → arb.contenido a p = an.contenido →
    e.reglas an.regla = some r →
    verifica arb an.donde (arb.reemplazar a p nuevo) nuevo = false →
    NoEscribe Dk G w s (m.editar w s au n nuevo) .nada
  /-- "Si tocó la misma, hay un choque, y se muestra." Se compara el contenido exacto, no lo
      que la regla observa. Descarta al que pisa lo que otro escribió. -/
  choca_si_cambio : ∀ w s au n nuevo an f a p, au.esCalculo = false →
    (G.ver s).anclaVigente n = some an →
    ubicar arb (Dk.leer w) an.donde = some (f, a, p) → arb.contenido a p ≠ an.contenido →
    NoEscribe Dk G w s (m.editar w s au n nuevo) (.choque nuevo (some (arb.contenido a p)))
  /-- Si la parte ya no está, también es choque. Descarta al que la crea de nuevo en
      silencio. -/
  choca_si_falta : ∀ w s au n nuevo an, au.esCalculo = false →
    (G.ver s).anclaVigente n = some an → hallar arb (Dk.leer w) an.donde = .noHay →
    NoEscribe Dk G w s (m.editar w s au n nuevo) (.choque nuevo none)
  /-- Si no se pudo mirar, no se escribe. -/
  no_escribe_a_ciegas : ∀ w s au n nuevo an mo, au.esCalculo = false →
    (G.ver s).anclaVigente n = some an → hallar arb (Dk.leer w) an.donde = .noPude mo →
    NoEscribe Dk G w s (m.editar w s au n nuevo) .nada
  /-- Sin la regla no se puede hacer la huella del anclar de nuevo: no se escribe. -/
  sin_regla : ∀ w s au n nuevo an f a p, au.esCalculo = false →
    (G.ver s).anclaVigente n = some an →
    ubicar arb (Dk.leer w) an.donde = some (f, a, p) → arb.contenido a p = an.contenido →
    e.reglas an.regla = none → NoEscribe Dk G w s (m.editar w s au n nuevo) .nada
  /-- Editar reporta bien: un "no se hizo" trae su aviso. -/
  editar_reporta : ∀ w s au n nuevo, (m.editar w s au n nuevo).2.2.2.Bien

/-! ## Proyectar -/

/-- Lo que el módulo saca con una proyección comprobable alcanza para recuperar lo que la
    proyección dijo que conservaba. -/
theorem proyectado_se_recupera (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (h : m.Cumple Dk G arb e res) {T : Type}
    (p : Proyeccion T) (hp : p.Comprobable) (g : Grafo) :
    p.leer (m.proyectar p g) = p.conserva g := by
  rw [h.proyecta_lo_dicho, hp.se_recupera]

/-- El módulo que tira el texto no cumple: si saca lo mismo para dos grafos de los que la
    proyección conserva cosas distintas. Es el caso del concilio, a nivel del módulo. -/
theorem proyectar_tirando_no_cumple (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) {T : Type} (p : Proyeccion T)
    (hp : p.Comprobable) (g g' : Grafo) (hd : p.conserva g ≠ p.conserva g')
    (hm : m.proyectar p g = m.proyectar p g') : ¬ m.Cumple Dk G arb e res := by
  intro h
  rw [h.proyecta_lo_dicho, h.proyecta_lo_dicho] at hm
  exact hd (mismo_texto_mismo_conservado p hp g g' hm)

/-! ## La proyección original de un documento anclado como una sola parte -/

/-- Entrar un documento como una sola parte (un anclaje, un nodo) y sacarlo por ahí, en el
    modelo. Quién ancla, dónde, con qué regla y cómo se hace la huella llegan de afuera. -/
def originalDeUnaParte (au : Autor) (donde regla : String) (huella : String → Nat) :
    ProyeccionOriginal String :=
  { entrar := fun d g => (g.anclar au donde d (huella d) regla, g.siguiente)
    salir := fun g n => (g.anclaVigente n).map (·.contenido) }

/-- "Esa devuelve el documento tal como estaba": igualdad de textos, sin normalizar. -/
theorem originalDeUnaParte_devuelve (au : Autor) (donde regla : String)
    (huella : String → Nat) (hau : au.esCalculo = false) :
    (originalDeUnaParte au donde regla huella).Devuelve := by
  intro d g b
  have ha := anclar_un_nodo g b au donde d (huella d) regla hau
  simp only [originalDeUnaParte]
  rw [ha.2.2]
  rfl

/-! ## Editar -/

/-- Lo que se escribe es la fuente de ahora con solo esa parte cambiada: lo de antes y lo de
    después de la parte quedan como están hoy, no como estaban cuando se ancló. Así se
    conserva lo que otro tocó en otra parte. -/
theorem editar_conserva_lo_ajeno (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (harb : arb.Cumple) (e : Entorno) (res : String → Nat) (h : m.Cumple Dk G arb e res)
    (w : W) (s : S) (au : Autor) (n : Ident) (nuevo : String) (an : Ancla) (f : String)
    (a : A) (p : P) (r : String → String) (hau : au.esCalculo = false)
    (hv : (G.ver s).anclaVigente n = some an)
    (hu : ubicar arb (Dk.leer w) an.donde = some (f, a, p))
    (hc : arb.contenido a p = an.contenido) (hr : e.reglas an.regla = some r)
    (hver : verifica arb an.donde (arb.reemplazar a p nuevo) nuevo = true)
    (hok : (Dk.escribir w f (arb.reemplazar a p nuevo)).2 = .listo) :
    ∃ ahora pre post, Dk.leer w f = .hay ahora ∧ ahora = pre ++ an.contenido ++ post ∧
      (m.editar w s au n nuevo).2.2.1 = .escribir f (pre ++ nuevo ++ post) := by
  obtain ⟨t, ht, rfl, hp⟩ := ubicar_lee arb harb (Dk.leer w) _ f a p hu
  refine ⟨t, (arb.contexto (arb.leer t) p).1, (arb.contexto (arb.leer t) p).2, ht, ?_,
    (h.escribe_sobre_lo_visto w s au n nuevo an f _ p r hau hv hu hc hr hver hok).2.1⟩
  rw [← hc]
  exact ModuloArboles.en_su_lugar arb harb t p hp

/-- Editar sin cambiar nada escribe la fuente tal como está. -/
theorem editar_lo_mismo_no_toca (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (harb : arb.Cumple) (e : Entorno) (res : String → Nat) (h : m.Cumple Dk G arb e res)
    (w : W) (s : S) (au : Autor) (n : Ident) (an : Ancla) (f : String) (a : A) (p : P)
    (r : String → String) (hau : au.esCalculo = false)
    (hv : (G.ver s).anclaVigente n = some an)
    (hu : ubicar arb (Dk.leer w) an.donde = some (f, a, p))
    (hc : arb.contenido a p = an.contenido) (hr : e.reglas an.regla = some r)
    (hver : verifica arb an.donde (arb.reemplazar a p an.contenido) an.contenido = true)
    (hok : (Dk.escribir w f (arb.reemplazar a p an.contenido)).2 = .listo) :
    ∃ ahora, Dk.leer w f = .hay ahora ∧ (m.editar w s au n an.contenido).2.2.1 = .escribir f ahora := by
  obtain ⟨t, pre, post, ht, he, hed⟩ :=
    editar_conserva_lo_ajeno m Dk G arb harb e res h w s au n an.contenido an f a p r hau hv hu hc hr hver hok
  exact ⟨t, ht, by rw [hed, ← he]⟩

/-- Después de editar, el nodo es el mismo, su ancla vigente guarda el contenido nuevo, y el
    nodo no queda como cambiado afuera por su propia edición. -/
theorem editar_reancla (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (h : m.Cumple Dk G arb e res) (w : W) (s : S)
    (au : Autor) (n : Ident) (nuevo : String) (an : Ancla) (f : String) (a : A) (p : P)
    (r : String → String) (hau : au.esCalculo = false) (hn : n ∈ (G.ver s).nodos)
    (hv : (G.ver s).anclaVigente n = some an)
    (hu : ubicar arb (Dk.leer w) an.donde = some (f, a, p))
    (hc : arb.contenido a p = an.contenido) (hr : e.reglas an.regla = some r)
    (hver : verifica arb an.donde (arb.reemplazar a p nuevo) nuevo = true)
    (hok : (Dk.escribir w f (arb.reemplazar a p nuevo)).2 = .listo) :
    (∀ x, x ∈ (G.ver (m.editar w s au n nuevo).2.1).nodos ↔ x ∈ (G.ver s).nodos) ∧
    m.sacar (m.editar w s au n nuevo).2.1 n = some nuevo ∧
    ¬ (G.ver (m.editar w s au n nuevo).2.1).cambiado n := by
  have hd := (h.escribe_sobre_lo_visto w s au n nuevo an f a p r hau hv hu hc hr hver hok).2.2.1
  obtain ⟨h1, ⟨an', hv', _, _, hc', _, _⟩, h3⟩ :=
    ModuloAnclaje.deja_reanclado G s _ au n an.donde nuevo _ an.regla "edición" hn hau hd
  refine ⟨h1, ?_, h3⟩
  rw [h.saca_lo_visto, hv']
  simp [hc']

/-- Lo que la verificación asegura: si en el texto que se escribió la dirección del ancla
    nombra la parte con el contenido nuevo, buscar el "dónde" en un afuera donde esa fuente
    dice ese texto halla el contenido nuevo. -/
theorem verifica_hallar (arb : ModuloArboles A P D) (af0 af : Afuera)
    (donde f : String) (a : A) (p : P) (texto nuevo : String)
    (hu : ubicar arb af0 donde = some (f, a, p))
    (hv : verifica arb donde texto nuevo = true) (hf : af f = .hay texto) :
    hallar arb af donde = .hay nuevo := by
  unfold verifica at hv
  unfold ubicar at hu
  unfold hallar
  cases hl : arb.lugar donde with
  | none => simp [hl] at hv
  | some fd =>
    obtain ⟨f', d⟩ := fd
    simp only [hl] at hv hu ⊢
    have hf' : f' = f := by
      cases h0 : af0 f' with
      | noPude mo => simp [h0] at hu
      | noHay => simp [h0] at hu
      | hay t =>
        simp only [h0] at hu
        cases hres : arb.resolver (arb.leer t) d with
        | nil => simp [hres] at hu
        | cons q qs =>
          cases qs with
          | nil => simp [hres] at hu; exact hu.1
          | cons q' qs' => simp [hres] at hu
    subst hf'
    simp only [hf]
    cases hr : arb.resolver (arb.leer texto) d with
    | nil => simp [hr] at hv
    | cons q qs =>
      cases qs with
      | nil => simp [hr] at hv ⊢; exact hv
      | cons q' qs' => simp [hr] at hv

/-- Después de editar, visto en el disco: la fuente dice el texto que editar entregó, las
    demás fuentes dicen lo mismo que antes, y buscar el "dónde" del ancla halla el contenido
    nuevo. Con esto, comprobar después de editar contesta "igual". -/
theorem editar_en_el_disco (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (hD : Dk.Cumple)
    (G : ModuloGrafo S) (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat)
    (h : m.Cumple Dk G arb e res) (w : W) (s : S) (au : Autor) (n : Ident) (nuevo : String)
    (an : Ancla) (f : String) (a : A) (p : P) (r : String → String)
    (hau : au.esCalculo = false) (hv : (G.ver s).anclaVigente n = some an)
    (hu : ubicar arb (Dk.leer w) an.donde = some (f, a, p))
    (hc : arb.contenido a p = an.contenido) (hr : e.reglas an.regla = some r)
    (hver : verifica arb an.donde (arb.reemplazar a p nuevo) nuevo = true)
    (hok : (Dk.escribir w f (arb.reemplazar a p nuevo)).2 = .listo) :
    Dk.leer (m.editar w s au n nuevo).1 f = .hay (arb.reemplazar a p nuevo) ∧
    (∀ f', f' ≠ f → Dk.leer (m.editar w s au n nuevo).1 f' = Dk.leer w f') ∧
    hallar arb (Dk.leer (m.editar w s au n nuevo).1) an.donde = .hay nuevo := by
  have hw := (h.escribe_sobre_lo_visto w s au n nuevo an f a p r hau hv hu hc hr hver hok).1
  rw [hw]
  have h1 := PuertoDisco.leer_tras_escribir Dk hD w f _ hok
  exact ⟨h1, fun f' hne => PuertoDisco.escribir_no_toca_otra Dk hD w f f' _ hne,
    verifica_hallar arb (Dk.leer w) _ an.donde f a p _ nuevo hu hver h1⟩

/-- Si editar no escribe, el disco dice lo mismo en todas las fuentes. -/
theorem no_escribe_no_toca_el_disco (Dk : PuertoDisco W) (hD : Dk.Cumple) (G : ModuloGrafo S)
    (w : W) (s : S) (x : W × S × Edicion × Reporte) (ed : Edicion)
    (hn : NoEscribe Dk G w s x ed) (f : String) : Dk.leer x.1 f = Dk.leer w f := by
  rw [hD.lee_lo_que_hay, hD.lee_lo_que_hay, hn.1]

/-- El que escribe y deja la parte ilegible: si decide escribir cuando en el texto nuevo la
    dirección del ancla ya no nombra la parte con el contenido nuevo, no cumple. -/
theorem escribir_sin_verificar_no_cumple (m : ModuloProyeccion W S) (Dk : PuertoDisco W)
    (G : ModuloGrafo S) (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (w : W)
    (s : S) (au : Autor) (n : Ident) (nuevo : String) (an : Ancla) (f : String) (a : A) (p : P)
    (r : String → String) (hau : au.esCalculo = false)
    (hv : (G.ver s).anclaVigente n = some an)
    (hu : ubicar arb (Dk.leer w) an.donde = some (f, a, p))
    (hc : arb.contenido a p = an.contenido) (hr : e.reglas an.regla = some r)
    (hver : verifica arb an.donde (arb.reemplazar a p nuevo) nuevo = false)
    (f' texto : String) (he : (m.editar w s au n nuevo).2.2.1 = .escribir f' texto) :
    ¬ m.Cumple Dk G arb e res := by
  intro h
  rw [(h.no_verifica w s au n nuevo an f a p r hau hv hu hc hr hver).2.1] at he
  cases he

/-! ## Editar y `fusionar`

La parte que se edita, vista como una sola clave: la base es lo que el ancla vio, lo mío es el
contenido nuevo y lo suyo es lo que hay ahora. Esto une `base` con el ancla. -/

/-- Donde `fusionar` muestra un choque, editar también, y no escribe. -/
theorem choque_de_fusion_es_choque (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (h : m.Cumple Dk G arb e res) (w : W) (s : S)
    (au : Autor) (n : Ident) (nuevo : String) (an : Ancla) (f : String) (a : A) (p : P)
    (hau : au.esCalculo = false) (hv : (G.ver s).anclaVigente n = some an)
    (hu : ubicar arb (Dk.leer w) an.donde = some (f, a, p)) (x y : String)
    (hf : fusionar (fun _ : Unit => an.contenido) (fun _ => nuevo)
      (fun _ => arb.contenido a p) () = .choque x y) :
    (m.editar w s au n nuevo).2.2.1 = .choque nuevo (some (arb.contenido a p)) := by
  apply (h.choca_si_cambio w s au n nuevo an f a p hau hv hu ?_).2.1
  intro hc
  rw [fusion_conserva_lo_mio _ _ _ () hc] at hf
  cases hf

/-- Donde editar escribe, `fusionar` deja lo mío: lo escrito en la parte es lo que la fusión
    dice. -/
theorem escribir_es_lo_de_fusion (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (h : m.Cumple Dk G arb e res) (w : W) (s : S)
    (au : Autor) (n : Ident) (nuevo : String) (an : Ancla) (f : String) (a : A) (p : P)
    (hau : au.esCalculo = false) (hv : (G.ver s).anclaVigente n = some an)
    (hu : ubicar arb (Dk.leer w) an.donde = some (f, a, p)) (texto : String)
    (he : (m.editar w s au n nuevo).2.2.1 = .escribir f texto) :
    fusionar (fun _ : Unit => an.contenido) (fun _ => nuevo)
      (fun _ => arb.contenido a p) () = .queda nuevo := by
  apply fusion_conserva_lo_mio
  show arb.contenido a p = an.contenido
  apply Decidable.byContradiction
  intro hc
  rw [(h.choca_si_cambio w s au n nuevo an f a p hau hv hu hc).2.1] at he
  cases he

/-- Ningún "no se hizo" de editar va sin su aviso: el choque, el no poder mirar, el nodo sin
    ancla y el autor que es un cálculo dicen por qué. -/
theorem no_se_hizo_trae_aviso (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (h : m.Cumple Dk G arb e res) (w : W) (s : S)
    (au : Autor) (n : Ident) (nuevo : String)
    (hr : (m.editar w s au n nuevo).2.2.2.resultado = .noSeHizo) :
    (m.editar w s au n nuevo).2.2.2.avisos ≠ [] :=
  (h.editar_reporta w s au n nuevo).no_callado hr

/-!
DECISIÓN PENDIENTE: editar es más duro que `fusionar` en dos casos, y los dos salen de la
regla "si no es lo que se vio, choque":
- lo de afuera cambió y mi edición no cambia nada: `fusionar` deja lo del otro; editar choca;
- los dos dejamos lo mismo: `fusionar` no choca (decisión pendiente 9 de
  `docs/spec/lean/README.md`); editar choca.
-/

/-! ## Implementaciones tramposas que el contrato descarta -/

/-- El que pisa: si escribe cuando la parte ya no dice lo que se vio, no cumple. -/
theorem pisar_no_cumple (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (w : W) (s : S) (au : Autor) (n : Ident)
    (nuevo : String) (an : Ancla) (f : String) (a : A) (p : P) (hau : au.esCalculo = false)
    (hv : (G.ver s).anclaVigente n = some an)
    (hu : ubicar arb (Dk.leer w) an.donde = some (f, a, p))
    (hc : arb.contenido a p ≠ an.contenido) (f' texto : String)
    (he : (m.editar w s au n nuevo).2.2.1 = .escribir f' texto) : ¬ m.Cumple Dk G arb e res := by
  intro h
  rw [(h.choca_si_cambio w s au n nuevo an f a p hau hv hu hc).2.1] at he
  cases he

/-- El que no escribe: si nunca decide escribir, no cumple en cuanto la parte dice lo que se
    vio. -/
theorem no_escribir_no_cumple (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat)
    (hm : ∀ w s au n nuevo f texto, (m.editar w s au n nuevo).2.2.1 ≠ .escribir f texto)
    (w : W) (s : S) (au : Autor) (n : Ident) (nuevo : String) (an : Ancla)
    (f : String) (a : A) (p : P) (r : String → String) (hau : au.esCalculo = false)
    (hv : (G.ver s).anclaVigente n = some an)
    (hu : ubicar arb (Dk.leer w) an.donde = some (f, a, p))
    (hc : arb.contenido a p = an.contenido) (hr : e.reglas an.regla = some r)
    (hver : verifica arb an.donde (arb.reemplazar a p nuevo) nuevo = true)
    (hok : (Dk.escribir w f (arb.reemplazar a p nuevo)).2 = .listo) :
    ¬ m.Cumple Dk G arb e res :=
  fun h => hm w s au n nuevo _ _
    (h.escribe_sobre_lo_visto w s au n nuevo an f a p r hau hv hu hc hr hver hok).2.1

/-- El que escribe sobre la versión vieja: si lo que escribe no lleva lo que hoy hay antes y
    después de la parte, no cumple. Aquí, con la fuente de ahora distinta de lo escrito al
    editar sin cambios. -/
theorem escribir_lo_viejo_no_cumple (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (harb : arb.Cumple) (e : Entorno) (res : String → Nat) (w : W) (s : S)
    (au : Autor) (n : Ident) (an : Ancla) (f : String) (a : A) (p : P) (r : String → String)
    (hau : au.esCalculo = false) (hv : (G.ver s).anclaVigente n = some an)
    (hu : ubicar arb (Dk.leer w) an.donde = some (f, a, p))
    (hc : arb.contenido a p = an.contenido) (hr : e.reglas an.regla = some r)
    (hver : verifica arb an.donde (arb.reemplazar a p an.contenido) an.contenido = true)
    (hok : (Dk.escribir w f (arb.reemplazar a p an.contenido)).2 = .listo)
    (ahora viejo : String) (ht : Dk.leer w f = .hay ahora) (hd : viejo ≠ ahora)
    (he : (m.editar w s au n an.contenido).2.2.1 = .escribir f viejo) : ¬ m.Cumple Dk G arb e res := by
  intro h
  obtain ⟨t, ht', he'⟩ :=
    editar_lo_mismo_no_toca m Dk G arb harb e res h w s au n an f a p r hau hv hu hc hr hver hok
  rw [ht] at ht'
  cases ht'
  rw [he] at he'
  injection he' with _ hx
  exact hd hx

/-- El que escribe y no ancla de nuevo: si decide escribir y lo que se ve del grafo queda
    igual, no cumple. Es el caso del concilio: el archivo decía "b" y el ancla seguía en
    "a". -/
theorem escribir_sin_reanclar_no_cumple (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (w : W) (s : S) (au : Autor) (n : Ident)
    (nuevo : String) (an : Ancla) (f : String) (a : A) (p : P) (r : String → String)
    (hau : au.esCalculo = false) (hn : n ∈ (G.ver s).nodos)
    (hv : (G.ver s).anclaVigente n = some an)
    (hu : ubicar arb (Dk.leer w) an.donde = some (f, a, p))
    (hc : arb.contenido a p = an.contenido) (hr : e.reglas an.regla = some r)
    (hver : verifica arb an.donde (arb.reemplazar a p nuevo) nuevo = true)
    (hok : (Dk.escribir w f (arb.reemplazar a p nuevo)).2 = .listo)
    (hdif : nuevo ≠ an.contenido)
    (hm : G.ver (m.editar w s au n nuevo).2.1 = G.ver s) : ¬ m.Cumple Dk G arb e res := by
  intro h
  have := (editar_reancla m Dk G arb e res h w s au n nuevo an f a p r hau hn hv hu hc hr hver hok).2.1
  rw [h.saca_lo_visto, hm, hv] at this
  simp at this
  exact hdif this.symm

/-- El que deja editar a un cálculo: si decide escribir con un cálculo de autor, no cumple. -/
theorem calculo_que_edita_no_cumple (m : ModuloProyeccion W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (w : W) (s : S) (au : Autor) (n : Ident)
    (nuevo f texto : String) (hau : au.esCalculo = true)
    (he : (m.editar w s au n nuevo).2.2.1 = .escribir f texto) : ¬ m.Cumple Dk G arb e res := by
  intro h
  rw [(h.calculo_no_edita w s au n nuevo hau).2.1] at he
  cases he

/-! ## El contrato se puede cumplir -/

/-- Editar, en la implementación de referencia. -/
def editarRef (Dk : PuertoDisco W) (arb : ModuloArboles A P D) (e : Entorno)
    (res : String → Nat) (w : W) (s : GrafoBien) (au : Autor) (n : Ident) (nuevo : String) :
    W × GrafoBien × Edicion × Reporte :=
  if au.esCalculo = true then
    (w, s, .nada, .noSeHizo (Aviso.de "edicion.autor" "nodo"
      "no se editó: un cálculo no edita" .adentro))
  else
    match s.val.anclaVigente n with
    | none => (w, s, .nada, .noSeHizo (Aviso.de "edicion.sin_ancla" "nodo"
        "no se editó: el nodo no tiene ancla" .adentro))
    | some an =>
      match ubicar arb (Dk.leer w) an.donde with
      | some (f, a, p) =>
        if arb.contenido a p = an.contenido then
          match e.reglas an.regla with
          | some r =>
            if verifica arb an.donde (arb.reemplazar a p nuevo) nuevo = true then
              match (Dk.escribir w f (arb.reemplazar a p nuevo)).2 with
              | .listo =>
                ((Dk.escribir w f (arb.reemplazar a p nuevo)).1,
                  ⟨s.val.reanclar au n an.donde nuevo (res (r nuevo)) an.regla "edición",
                    pasoAncla_bien _ s.property
                      (.reanclar au n an.donde nuevo (res (r nuevo)) an.regla "edición")⟩,
                  .escribir f (arb.reemplazar a p nuevo), .hecho)
              | .noPude mo => (w, s, .nada, .noSeHizo (Aviso.falla "edicion.sin_escribir" f mo))
            else
              (w, s, .nada, .noSeHizo (Aviso.de "edicion.estructura" an.donde
                "no se escribió: con ese contenido la dirección ya no nombraría la parte"
                .adentro))
          | none => (w, s, .nada, .noSeHizo (Aviso.noMire "edicion.regla" an.regla
              "no se conoce la regla de lectura"))
        else
          (w, s, .choque nuevo (some (arb.contenido a p)),
            .noSeHizo (Aviso.de "edicion.choque" an.donde
              "no se escribió: la parte ya no dice lo que se vio" .estadoDeAfuera))
      | none =>
        match hallar arb (Dk.leer w) an.donde with
        | .noHay =>
          (w, s, .choque nuevo none,
            .noSeHizo (Aviso.de "edicion.choque" an.donde
              "no se escribió: la parte ya no está" .estadoDeAfuera))
        | .noPude mo => (w, s, .nada, .noSeHizo (Aviso.falla "edicion.sin_mirar" an.donde mo))
        | .hay _ =>
          (w, s, .nada, .noSeHizo (Aviso.noMire "edicion.sin_mirar" an.donde "la parte"))

/-- La implementación de referencia, sobre cualquier puerto de disco y cualquier Árboles. -/
def referencia (Dk : PuertoDisco W) (arb : ModuloArboles A P D) (e : Entorno)
    (res : String → Nat) : ModuloProyeccion W GrafoBien :=
  { proyectar := fun p g => p.salir g
    sacar := fun s n => (s.val.anclaVigente n).map (·.contenido)
    editar := editarRef Dk arb e res }

theorem referencia_cumple (Dk : PuertoDisco W) (arb : ModuloArboles A P D) (e : Entorno)
    (res : String → Nat) :
    (referencia Dk arb e res).Cumple Dk ModuloGrafo.referencia arb e res :=
  { proyecta_lo_dicho := fun _ _ _ => rfl
    saca_lo_visto := fun _ _ => rfl
    calculo_no_edita := fun w s au n nuevo hau => by
      simp [NoEscribe, referencia, editarRef, hau, Reporte.noSeHizo]
    sin_ancla := fun w s au n nuevo hv => by
      have hv' : s.val.anclaVigente n = none := hv
      cases hau : au.esCalculo <;>
        simp [NoEscribe, referencia, editarRef, hau, hv', Reporte.noSeHizo]
    escribe_sobre_lo_visto := fun w s au n nuevo an f a p r hau hv hu hc hr hver hok => by
      have hv' : s.val.anclaVigente n = some an := hv
      have : (referencia Dk arb e res).editar w s au n nuevo =
          ((Dk.escribir w f (arb.reemplazar a p nuevo)).1,
            ⟨s.val.reanclar au n an.donde nuevo (res (r nuevo)) an.regla "edición",
              pasoAncla_bien _ s.property
                (.reanclar au n an.donde nuevo (res (r nuevo)) an.regla "edición")⟩,
            .escribir f (arb.reemplazar a p nuevo), .hecho) := by
        simp [referencia, editarRef, hau, hv', hu, hc, hr, hver, hok]
      rw [this]
      exact ⟨rfl, rfl, ⟨s.val.siguiente, s.val.reloj, s.property.libre, Grafo.Equiv.refl _⟩, rfl⟩
    puerto_no_pudo := fun w s au n nuevo an f a p r mo hau hv hu hc hr hver hok => by
      have hv' : s.val.anclaVigente n = some an := hv
      simp [NoEscribe, referencia, editarRef, hau, hv', hu, hc, hr, hver, hok, Reporte.noSeHizo]
    no_verifica := fun w s au n nuevo an f a p r hau hv hu hc hr hver => by
      have hv' : s.val.anclaVigente n = some an := hv
      simp [NoEscribe, referencia, editarRef, hau, hv', hu, hc, hr, hver, Reporte.noSeHizo]
    choca_si_cambio := fun w s au n nuevo an f a p hau hv hu hc => by
      have hv' : s.val.anclaVigente n = some an := hv
      simp [NoEscribe, referencia, editarRef, hau, hv', hu, hc, Reporte.noSeHizo]
    choca_si_falta := fun w s au n nuevo an hau hv hh => by
      have hv' : s.val.anclaVigente n = some an := hv
      cases hu : ubicar arb (Dk.leer w) an.donde with
      | some x =>
        obtain ⟨f, a, p⟩ := x
        rw [ubicar_hallar arb (Dk.leer w) _ f a p hu] at hh
        cases hh
      | none => simp [NoEscribe, referencia, editarRef, hau, hv', hu, hh, Reporte.noSeHizo]
    no_escribe_a_ciegas := fun w s au n nuevo an mo hau hv hh => by
      have hv' : s.val.anclaVigente n = some an := hv
      cases hu : ubicar arb (Dk.leer w) an.donde with
      | some x =>
        obtain ⟨f, a, p⟩ := x
        rw [ubicar_hallar arb (Dk.leer w) _ f a p hu] at hh
        cases hh
      | none => simp [NoEscribe, referencia, editarRef, hau, hv', hu, hh, Reporte.noSeHizo]
    sin_regla := fun w s au n nuevo an f a p hau hv hu hc hr => by
      have hv' : s.val.anclaVigente n = some an := hv
      simp [NoEscribe, referencia, editarRef, hau, hv', hu, hc, hr, Reporte.noSeHizo]
    editar_reporta := fun w s au n nuevo => by
      simp only [referencia, editarRef]
      split
      · exact Reporte.noSeHizo_bien _ (by simp [Aviso.de])
      · split
        · exact Reporte.noSeHizo_bien _ (by simp [Aviso.de])
        · split
          · split
            · split
              · split
                · split
                  · exact Reporte.hecho_bien
                  · exact Reporte.noSeHizo_bien _ (Aviso.falla_dice _ _ _)
                · exact Reporte.noSeHizo_bien _ (by simp [Aviso.de])
              · exact Reporte.noSeHizo_bien _ (texto_lleno _ _ (by decide))
            · exact Reporte.noSeHizo_bien _ (by simp [Aviso.de])
          · split
            · exact Reporte.noSeHizo_bien _ (by simp [Aviso.de])
            · exact Reporte.noSeHizo_bien _ (Aviso.falla_dice _ _ _)
            · exact Reporte.noSeHizo_bien _ (texto_lleno _ _ (by decide)) }

/-!
## Abierto

- **La estructura de un documento anclado entero** (decisión pendiente, arriba). Sin ella no
  se prueba "se lo recupera entero o por secciones" para un documento con partes.
- **Partes que otro insertó, borró o cambió de orden.** `fusionar` supone las mismas claves.
  Aquí la clave es una sola: la dirección del ancla. Si otro insertó algo antes y la
  dirección es por posición, editar ve otra cosa en ese lugar y choca.
- **Cómo se resuelve un choque.**
- **Una proyección total a texto.** `Proyeccion.Total` solo tiene de ejemplo la identidad.
- **La unidad de pérdida** (decisión pendiente 23).
- **Proyectar con pérdida y editar por ahí** (`ProyeccionEditable`): este módulo solo edita
  por la parte anclada.
-/

end ModuloProyeccion

end SldbSpec
