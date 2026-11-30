/-
  Contrato del módulo Anclaje.

  `docs/spec/mecanismos/modulos.md`: "Ata un nodo a una parte de una fuente, recuerda qué vio
  y nota que cambió. Entrega: anclar, comprobar, anclar de nuevo. No decide qué significa el
  cambio ni a quién afecta."

  `docs/spec/estructuras.md`, "Ancla": dónde ("cómo encontrar la parte ahora"), qué se vio ("el
  contenido de la parte y su huella") y con qué regla se leyó ("qué cuenta como cambio y qué
  no. Dos lecturas distintas de la misma parte dan dos huellas").

  El ancla, el ancla vigente, "cambió afuera" y las tres operaciones que escriben en el grafo
  (anclar, notar un cambio, anclar de nuevo) están en `Modulos/AnclajeModelo.lean`, definidas
  como secuencias de operaciones de Grafo. Este archivo es el contrato.

  Anclaje aplica lo que decide: sus operaciones reciben el estado y lo devuelven cambiado, con
  un reporte. Qué queda en el grafo se dice contra el modelo, salvo la identidad, el instante
  y el orden (`ModuloGrafo.Deja`).

  Usa el vocabulario base (`Modulos/Hallazgos.lean`) y no define el suyo:
  - lo que hay en un "dónde" es una `Lectura`: hay esto, no hay, o no pude con su motivo;
  - comprobar entrega una `Vista`: lo que vio (igual, cambió, desapareció), o "no se pudo
    mirar" con su aviso;
  - anclar, notar un cambio y anclar de nuevo terminan con un `Reporte`: se hizo, no hacía
    falta, o no se hizo con un aviso que dice por qué.

  Qué se fijó con el coordinador (2026-11-30):

  - Una parte se reconoce por la dirección que guardó el ancla, y por nada más. La huella solo
    dice si cambió. "Se la nombra por dónde está, y si se mueve, ese lugar nombra lo que haya
    ahí ahora" (`docs/spec/principios/README.md`, "Afuera, y los sensores"). No se busca en
    otro lado: "la reconexión es consecuencia de un anclaje nuevo" (JP, 2026-11-27).
  - Anclar una parte que contiene otras da un nodo, y ninguna relación.
  - La huella es función del contenido y de la regla: el resumen de lo que la regla observa.
    Es la decisión pendiente 14 de `docs/spec/lean/README.md`; este contrato la fija así, y
    JP la confirma.
  - Comprobar es exacto respecto de la regla. La huella es un atajo en un solo sentido:
    huellas distintas, observado distinto. Nunca al revés ("no prueba que dos partes sean
    iguales", `docs/spec/estructuras.md`, "Huella").
  - Notar un cambio sigue a comprobar: queda dicho siempre que la regla observa otra cosa,
    aunque la huella coincida. Antes notar decidía por la huella.
  - "No se pudo mirar" no deja ningún hecho (principio 8: "no hay" no es "no se miró").
  - Reformatear: lo decide la regla de lectura.
-/
import SldbSpec.Modulos.AnclajeModelo
import SldbSpec.Modulos.Grafo
import SldbSpec.Modulos.Arboles
import SldbSpec.Modulos.Puertos

namespace SldbSpec

/-- El afuera en un momento: qué hay en cada fuente. Es lo que contesta leer del puerto de
    disco: el texto, "no hay", o "no pude" con su motivo. -/
abbrev Afuera := String → Lectura String

/-- Las reglas de lectura, por nombre. Una regla dice qué se observa de un contenido: ahí se
    decide qué cuenta como cambio y qué no.

    Son contenido declarado, como una regla o una consulta guardada: alguien las declara, no
    son código del kernel. ABIERTO: dónde se declaran (en el grafo, en el store, en un
    paquete). Aquí llegan como dato.

    Lo demás que antes llegaba aquí ya tiene dueño: leer un "dónde" es de Árboles
    (`ModuloArboles.lugar`), la huella es de Anclaje (`ModuloAnclaje.resumen`) y abrir una
    fuente es el puerto de disco (`PuertoDisco.leer`). -/
structure Entorno where
  reglas : String → Option (String → String)

/-- Buscar la parte de un "dónde": se abre la fuente, se lee como árbol y se resuelve la
    dirección. Contesta con la lectura de tres casos:
    - hay: la dirección nombra una parte, y este es su contenido exacto;
    - no hay: la fuente no está, o la dirección no nombra nada;
    - no pude: no se pudo abrir la fuente, no se entiende el "dónde", o la dirección nombra
      más de una parte. No se elige. Siempre con el motivo.

    Es el único uso que Anclaje hace de Árboles, y la única forma de reconocer una parte. -/
def hallar {A P D : Type} (arb : ModuloArboles A P D) (af : Afuera)
    (donde : String) : Lectura String :=
  match arb.lugar donde with
  | none => .noPude "no se entiende el dónde"
  | some (f, d) =>
    match af f with
    | .noPude m => .noPude m
    | .noHay => .noHay
    | .hay t =>
      match arb.resolver (arb.leer t) d with
      | [] => .noHay
      | [p] => .hay (arb.contenido (arb.leer t) p)
      | _ => .noPude "la dirección nombra más de una parte"

/-- Las direcciones que Árboles entrega sirven para anclar: el "dónde" hecho con la dirección
    de una parte de la fuente de ahora halla esa parte, con su contenido exacto. Es lo que
    faltaba para que un Anclaje que cumple no pueda quedarse sin anclar nunca. -/
theorem hallar_direccion {A P D : Type} (arb : ModuloArboles A P D) (harb : arb.Cumple)
    (af : Afuera) (fuente t : String) (p : P) (ht : af fuente = .hay t)
    (hp : arb.Parte (arb.leer t) p) :
    hallar arb af (arb.donde fuente (arb.direccion (arb.leer t) p)) =
      .hay (arb.contenido (arb.leer t) p) := by
  simp [hallar, harb.donde_ida_y_vuelta, ht, harb.direccion_resuelve t p hp]

/-- Lo que hay detrás de un "hay": la fuente se pudo leer y la dirección nombra una sola
    parte, con ese contenido. -/
theorem hallar_hay {A P D : Type} (arb : ModuloArboles A P D) (af : Afuera) (donde c : String)
    (h : hallar arb af donde = .hay c) :
    ∃ f d t p, arb.lugar donde = some (f, d) ∧ af f = .hay t ∧
      arb.resolver (arb.leer t) d = [p] ∧ arb.contenido (arb.leer t) p = c := by
  unfold hallar at h
  cases hl : arb.lugar donde with
  | none => simp [hl] at h
  | some fd =>
    obtain ⟨f, d⟩ := fd
    simp only [hl] at h
    cases ht : af f with
    | noPude mo => simp [ht] at h
    | noHay => simp [ht] at h
    | hay t =>
      simp only [ht] at h
      cases hres : arb.resolver (arb.leer t) d with
      | nil => simp [hres] at h
      | cons q qs =>
        cases qs with
        | nil => simp [hres] at h; exact ⟨f, d, t, q, rfl, ht, hres, h⟩
        | cons q' qs' => simp [hres] at h

/-- Si la fuente cambia y la dirección aguanta el cambio, buscar el "dónde" halla lo mismo. -/
theorem hallar_aguanta {A P D : Type} (arb : ModuloArboles A P D) (af af' : Afuera)
    (donde c f t t' : String) (d : D) (h : hallar arb af donde = .hay c)
    (hl : arb.lugar donde = some (f, d)) (ht : af f = .hay t) (ht' : af' f = .hay t')
    (hag : arb.Aguanta t t' d) : hallar arb af' donde = .hay c := by
  obtain ⟨f0, d0, t0, p, hl0, ht0, hres, hc⟩ := hallar_hay arb af donde c h
  rw [hl] at hl0; cases hl0
  rw [ht] at ht0; cases ht0
  obtain ⟨p', hres', hc'⟩ := hag p hres
  simp [hallar, hl, ht', hres', hc', hc]

/-- Lo que comprobar ve. "No se pudo mirar" no está aquí: es el de todo el kernel
    (`Vista.noSeMiro`). -/
inductive Comprobacion where
  | igual
  /-- Lo que la regla observa ya no es lo que el ancla vio. Trae la huella de lo de ahora. -/
  | cambio (huella : Nat)
  | desaparecio
  deriving DecidableEq, Repr

/-- Una implementación del módulo Anclaje sobre un estado `S`. -/
structure ModuloAnclaje (W S : Type) where
  /-- La huella: el resumen de lo que la regla observa. Es de Anclaje y es cálculo puro: no
      es un puerto, y Puertos no la entrega. -/
  resumen : String → Nat
  /-- Anclar: autor, dónde y con qué regla. Deja un nodo nuevo con lo que se vio. -/
  anclar : W → S → Autor → String → String → S × Reporte
  /-- Comprobar un ancla contra lo que hay afuera ahora. No cambia nada. -/
  comprobar : W → Ancla → Vista Comprobacion
  /-- Notar un cambio: comprobar el ancla vigente de un nodo y dejar dicho lo que se vio. -/
  notar : W → S → Autor → Ident → S × Reporte
  /-- Anclar de nuevo un nodo que ya existe: autor, nodo, dónde, regla y motivo.

      ABIERTO: kimun separa releer (una observación nueva de la misma unidad) de reapuntar
      (cambiar el dónde, que se declara). Aquí es una sola operación. -/
  reanclar : W → S → Autor → Ident → String → String → String → S × Reporte

namespace ModuloAnclaje

variable {W S A P D : Type}

/-- El contrato. Da por cumplidos el puerto de disco (lo único que Anclaje sabe del afuera es
    lo que `leer` contesta), Grafo y Árboles, y recibe las reglas de lectura. -/
structure Cumple (m : ModuloAnclaje W S) (Dk : PuertoDisco W) (G : ModuloGrafo S) (arb : ModuloArboles A P D)
    (e : Entorno) : Prop where
  /-- Anclar guarda lo que hay: deja en el grafo lo que deja anclar del modelo con el
      contenido exacto de la parte y la huella de lo que la regla observa. Descarta al que
      ancla sin leer, al que inventa la huella y al que nunca ancla. -/
  ancla_lo_visto : ∀ w s au donde regla r c, e.reglas regla = some r →
    hallar arb (Dk.leer w) donde = .hay c → au.esCalculo = false →
    G.Deja s (m.anclar w s au donde regla).1
      (fun g => g.anclar au donde c (m.resumen (r c)) regla) ∧
    (m.anclar w s au donde regla).2.resultado = .seHizo
  /-- Sin parte, sin regla o con un cálculo de autor no se ancla: lo que se ve queda igual y
      el reporte dice "no se hizo". Descarta al que crea un nodo atado a nada. -/
  no_ancla_a_ciegas : ∀ w s au donde regla,
    (e.reglas regla = none ∨ (∀ c, hallar arb (Dk.leer w) donde ≠ .hay c) ∨ au.esCalculo = true) →
    G.ver (m.anclar w s au donde regla).1 = G.ver s ∧
    (m.anclar w s au donde regla).2.resultado = .noSeHizo
  /-- Anclar reporta bien: un "no se hizo" trae su aviso. -/
  anclar_reporta : ∀ w s au donde regla, (m.anclar w s au donde regla).2.Bien
  /-- "Igual" justo cuando la parte está y la regla observa lo mismo que en lo que el ancla
      guardó. Descarta al que nunca nota nada, y al que solo compara huellas. -/
  igual_exacto : ∀ w an, m.comprobar w an = .vio .igual ↔
    ∃ r c, e.reglas an.regla = some r ∧ hallar arb (Dk.leer w) an.donde = .hay c ∧
      r c = r an.contenido
  /-- "Cambió" justo cuando la parte está y la regla observa otra cosa. La huella que trae
      es la de lo de ahora. Descarta al que avisa cambios que no hay. -/
  cambio_exacto : ∀ w an h, m.comprobar w an = .vio (.cambio h) ↔
    ∃ r c, e.reglas an.regla = some r ∧ hallar arb (Dk.leer w) an.donde = .hay c ∧
      r c ≠ r an.contenido ∧ h = m.resumen (r c)
  /-- "Desapareció" justo cuando la fuente no está o la dirección no nombra nada. Descarta
      al que confunde "no está" con "no pude mirar". -/
  desaparecio_exacto : ∀ w an, m.comprobar w an = .vio .desaparecio ↔
    hallar arb (Dk.leer w) an.donde = .noHay
  /-- Notar un cambio sigue a comprobar. Si comprobar el ancla vigente contesta "cambió",
      queda dicho, coincida o no la huella. -/
  nota_cambio : ∀ w s au n an hu, (G.ver s).anclaVigente n = some an →
    m.comprobar w an = .vio (.cambio hu) →
    G.Deja s (m.notar w s au n).1 (fun g => g.notarCambio au n (some hu)) ∧
    (m.notar w s au n).2.resultado = .seHizo
  /-- Si contesta "desapareció", también queda dicho. -/
  nota_desaparicion : ∀ w s au n an, (G.ver s).anclaVigente n = some an →
    m.comprobar w an = .vio .desaparecio →
    G.Deja s (m.notar w s au n).1 (fun g => g.notarCambio au n none) ∧
    (m.notar w s au n).2.resultado = .seHizo
  /-- Si contesta "igual", no hacía falta: lo que se ve queda igual. -/
  nota_igual : ∀ w s au n an, (G.ver s).anclaVigente n = some an →
    m.comprobar w an = .vio .igual →
    G.ver (m.notar w s au n).1 = G.ver s ∧ (m.notar w s au n).2.resultado = .noHaciaFalta
  /-- Si no se pudo mirar, no se hizo: quien no pudo mirar no dice que algo cambió, ni que
      no cambió. -/
  nota_sin_mirar : ∀ w s au n an a as, (G.ver s).anclaVigente n = some an →
    m.comprobar w an = .noSeMiro a as →
    G.ver (m.notar w s au n).1 = G.ver s ∧ (m.notar w s au n).2.resultado = .noSeHizo
  /-- Un nodo sin ancla no siente nada. -/
  nota_sin_ancla : ∀ w s au n, (G.ver s).anclaVigente n = none →
    G.ver (m.notar w s au n).1 = G.ver s ∧ (m.notar w s au n).2.resultado = .noSeHizo
  notar_reporta : ∀ w s au n, (m.notar w s au n).2.Bien
  /-- Anclar de nuevo guarda lo que hay, igual que anclar, y lleva el motivo. -/
  reancla_lo_visto : ∀ w s au n donde regla motivo r c, e.reglas regla = some r →
    hallar arb (Dk.leer w) donde = .hay c → au.esCalculo = false → n ∈ (G.ver s).nodos →
    G.Deja s (m.reanclar w s au n donde regla motivo).1
      (fun g => g.reanclar au n donde c (m.resumen (r c)) regla motivo) ∧
    (m.reanclar w s au n donde regla motivo).2.resultado = .seHizo
  no_reancla_a_ciegas : ∀ w s au n donde regla motivo,
    (e.reglas regla = none ∨ (∀ c, hallar arb (Dk.leer w) donde ≠ .hay c) ∨ au.esCalculo = true ∨
      n ∉ (G.ver s).nodos) →
    G.ver (m.reanclar w s au n donde regla motivo).1 = G.ver s ∧
    (m.reanclar w s au n donde regla motivo).2.resultado = .noSeHizo
  reanclar_reporta : ∀ w s au n donde regla motivo,
    (m.reanclar w s au n donde regla motivo).2.Bien

/-! ## Lo que sale de las leyes -/

/-- "No se pudo mirar" es todo lo demás: no se pudo buscar la parte, o está y no se conoce la
    regla con que se leyó. Y siempre trae su aviso: no se puede construir sin él. -/
theorem noSePudo_exacto (m : ModuloAnclaje W S) (Dk : PuertoDisco W) (G : ModuloGrafo S) (arb : ModuloArboles A P D)
    (e : Entorno) (h : m.Cumple Dk G arb e) (w : W) (an : Ancla) :
    (∃ a as, m.comprobar w an = .noSeMiro a as) ↔
      (∃ mo, hallar arb (Dk.leer w) an.donde = .noPude mo) ∨
      (e.reglas an.regla = none ∧ ∃ c, hallar arb (Dk.leer w) an.donde = .hay c) := by
  have hi := h.igual_exacto w an
  have hc := fun x => h.cambio_exacto w an x
  have hd := h.desaparecio_exacto w an
  constructor
  · rintro ⟨a, as, hn⟩
    cases hh : hallar arb (Dk.leer w) an.donde with
    | noPude mo => exact Or.inl ⟨mo, rfl⟩
    | noHay => rw [hd.mpr hh] at hn; cases hn
    | hay c =>
      right
      cases hr : e.reglas an.regla with
      | none => exact ⟨rfl, c, rfl⟩
      | some r =>
        by_cases heq : r c = r an.contenido
        · rw [hi.mpr ⟨r, c, hr, hh, heq⟩] at hn; cases hn
        · rw [(hc _).mpr ⟨r, c, hr, hh, heq, rfl⟩] at hn; cases hn
  · intro hx
    cases hm : m.comprobar w an with
    | noSeMiro a as => exact ⟨a, as, rfl⟩
    | vio v =>
      cases v with
      | igual =>
        obtain ⟨r, c, hr, hh, _⟩ := hi.mp hm
        rcases hx with ⟨mo, hx⟩ | ⟨hx, _⟩
        · rw [hh] at hx; cases hx
        · rw [hr] at hx; cases hx
      | cambio x =>
        obtain ⟨r, c, hr, hh, _⟩ := (hc x).mp hm
        rcases hx with ⟨mo, hx⟩ | ⟨hx, _⟩
        · rw [hh] at hx; cases hx
        · rw [hr] at hx; cases hx
      | desaparecio =>
        have hh := hd.mp hm
        rcases hx with ⟨mo, hx⟩ | ⟨_, c, hx⟩
        · rw [hh] at hx; cases hx
        · rw [hh] at hx; cases hx

/-- Lo recién anclado no cambió: comprobar contra el mismo afuera contesta "igual". -/
theorem recien_anclado_igual (m : ModuloAnclaje W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (h : m.Cumple Dk G arb e) (w : W)
    (n : Ident) (donde regla c : String) (hu t : Nat) (r : String → String)
    (hr : e.reglas regla = some r) (hh : hallar arb (Dk.leer w) donde = .hay c) :
    m.comprobar w ⟨n, donde, c, hu, regla, t⟩ = .vio .igual :=
  (h.igual_exacto w _).mpr ⟨r, c, hr, hh, rfl⟩

/-- Anclar, visto en el grafo: nace un nodo, las relaciones son las mismas, el ancla vigente
    de ese nodo guarda lo que había afuera, y comprobarla en ese momento contesta "igual".
    Vale también si la parte contiene otras: un anclaje, un nodo (JP, 2026-11-27: "un anclaje
    crea solo un nodo"). -/
theorem anclar_en_el_grafo (m : ModuloAnclaje W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (h : m.Cumple Dk G arb e) (w : W) (s : S)
    (au : Autor) (donde regla c : String) (r : String → String) (hau : au.esCalculo = false)
    (hr : e.reglas regla = some r) (hh : hallar arb (Dk.leer w) donde = .hay c) :
    ∃ n an, n ∉ (G.ver s).nodos ∧ n ∈ (G.ver (m.anclar w s au donde regla).1).nodos ∧
      (∀ x, x ∈ (G.ver (m.anclar w s au donde regla).1).relaciones ↔
        x ∈ (G.ver s).relaciones) ∧
      (G.ver (m.anclar w s au donde regla).1).anclaVigente n = some an ∧
      an.nodo = n ∧ an.donde = donde ∧ an.contenido = c ∧ an.huella = m.resumen (r c) ∧
      an.regla = regla ∧ m.comprobar w an = .vio .igual := by
  obtain ⟨⟨i, t, hl, he⟩, _⟩ := h.ancla_lo_visto w s au donde regla r c hr hh hau
  have heq := anclar_eq ((G.ver s).con i t) au donde c (m.resumen (r c)) regla hau
  have hanc := anclar_anclas ((G.ver s).con i t) au donde c (m.resumen (r c)) regla hau
  simp only at he
  refine ⟨i, ⟨i, donde, c, m.resumen (r c), regla, t + 1⟩, hl.nodo, ?_, ?_, ?_, rfl, rfl, rfl,
    rfl, rfl, recien_anclado_igual m Dk G arb e h w _ donde regla c _ _ r hr hh⟩
  · exact he.nodos_ida i (by rw [heq]; simp [Grafo.con])
  · intro x
    have hrel : (((G.ver s).con i t).anclar au donde c (m.resumen (r c)) regla).relaciones =
        (G.ver s).relaciones := by rw [heq]; rfl
    constructor
    · intro hx
      obtain ⟨y, hy, rfl⟩ := he.rels_vuelta x hx
      rw [hrel] at hy; exact hy
    · intro hx
      exact he.rels_ida x (by rw [hrel]; exact hx)
  · have hmem : (⟨i, donde, c, m.resumen (r c), regla, t + 1⟩ : Ancla) ∈
        (G.ver (m.anclar w s au donde regla).1).anclas :=
      (he.anclas _).mp (by rw [hanc]; simp [Grafo.con])
    refine anclaVigente_estricta (a := ⟨i, donde, c, m.resumen (r c), regla, t + 1⟩) hmem ?_
    intro b hb _ hne
    have hb' := (he.anclas b).mpr hb
    rw [hanc] at hb'
    rcases List.mem_cons.mp hb' with x | x
    · exact absurd x hne
    · exact Nat.lt_succ_of_lt (anclas_antes_de (g := (G.ver s).con i t) (t := t) hl.instante b x)

/-- Toda parte que Árboles entrega se puede anclar: si la fuente se puede leer, la regla se
    conoce y el autor no es un cálculo, anclar con el "dónde" de esa parte reporta "se hizo".
    Con esto el Anclaje que nunca ancla ya no cumple con ningún Árboles que cumpla. -/
theorem ancla_lo_que_arboles_entrega (m : ModuloAnclaje W S) (Dk : PuertoDisco W)
    (G : ModuloGrafo S) (arb : ModuloArboles A P D) (harb : arb.Cumple) (e : Entorno)
    (h : m.Cumple Dk G arb e) (w : W) (s : S) (au : Autor) (fuente t regla : String) (p : P)
    (r : String → String) (hau : au.esCalculo = false) (hr : e.reglas regla = some r)
    (ht : Dk.leer w fuente = .hay t) (hp : arb.Parte (arb.leer t) p) :
    (m.anclar w s au (arb.donde fuente (arb.direccion (arb.leer t) p)) regla).2.resultado =
      .seHizo :=
  (h.ancla_lo_visto w s au _ regla r _ hr
    (hallar_direccion arb harb (Dk.leer w) fuente t p ht hp) hau).2

/-- El atajo de la huella, en el sentido en que vale. Si el ancla guardó la huella de lo que
    vio y la huella de lo de ahora es otra, comprobar contesta "cambió". -/
theorem huella_distinta_es_cambio (m : ModuloAnclaje W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (h : m.Cumple Dk G arb e) (w : W)
    (an : Ancla) (r : String → String) (c : String) (hr : e.reglas an.regla = some r)
    (hh : hallar arb (Dk.leer w) an.donde = .hay c)
    (hon : an.huella = m.resumen (r an.contenido)) (hd : m.resumen (r c) ≠ an.huella) :
    m.comprobar w an = .vio (.cambio (m.resumen (r c))) := by
  refine (h.cambio_exacto w an _).mpr ⟨r, c, hr, hh, ?_, rfl⟩
  intro heq
  exact hd (by rw [hon, heq])

/-- Reformatear lo decide la regla de lectura. La misma parte, vista con dos reglas: la que
    no mira el formato contesta "igual"; la que lo mira contesta "cambió". Cierra el caso
    que `docs/spec/principios/criterios.md` dejó sin decidir ("la huella cambia y el sentido
    no"). -/
theorem reformatear_lo_decide_la_regla (m : ModuloAnclaje W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (h : m.Cumple Dk G arb e) (w : W)
    (n : Ident) (donde visto ahora regla1 regla2 : String) (hu1 hu2 t : Nat)
    (r1 r2 : String → String) (h1 : e.reglas regla1 = some r1) (h2 : e.reglas regla2 = some r2)
    (hh : hallar arb (Dk.leer w) donde = .hay ahora)
    (igual1 : r1 ahora = r1 visto) (distinto2 : r2 ahora ≠ r2 visto) :
    m.comprobar w ⟨n, donde, visto, hu1, regla1, t⟩ = .vio .igual ∧
    m.comprobar w ⟨n, donde, visto, hu2, regla2, t⟩ = .vio (.cambio (m.resumen (r2 ahora))) :=
  ⟨(h.igual_exacto w _).mpr ⟨r1, ahora, h1, hh, igual1⟩,
   (h.cambio_exacto w _ _).mpr ⟨r2, ahora, h2, hh, distinto2, rfl⟩⟩

/-- Lo que deja notar un cambio, visto en el grafo: el nodo queda como cambiado afuera. -/
theorem deja_cambiado (G : ModuloGrafo S) (s s' : S) (au : Autor) (n : Ident)
    (hu : Option Nat) (an : Ancla) (hv : (G.ver s).anclaVigente n = some an)
    (hn : n ∈ (G.ver s).nodos) (hd : G.Deja s s' (fun g => g.notarCambio au n hu)) :
    (G.ver s').cambiado n := by
  obtain ⟨i, t, hl, he⟩ := hd
  exact cambiado_de he.igualSinCalculados n
    (notarCambio_deja_cambiado ((G.ver s).con i t) hl.instante au n hu an hv hn)

/-- Lo que deja anclar de nuevo, visto en el grafo: los nodos son los mismos, el ancla
    vigente del nodo es la nueva, con lo que se pasó, y el nodo ya no está como cambiado
    afuera. -/
theorem deja_reanclado (G : ModuloGrafo S) (s s' : S) (au : Autor) (n : Ident)
    (donde c : String) (hu : Nat) (regla motivo : String) (hn : n ∈ (G.ver s).nodos)
    (hau : au.esCalculo = false)
    (hd : G.Deja s s' (fun g => g.reanclar au n donde c hu regla motivo)) :
    (∀ x, x ∈ (G.ver s').nodos ↔ x ∈ (G.ver s).nodos) ∧
    (∃ an, (G.ver s').anclaVigente n = some an ∧ an.nodo = n ∧ an.donde = donde ∧
      an.contenido = c ∧ an.huella = hu ∧ an.regla = regla) ∧
    ¬ (G.ver s').cambiado n := by
  obtain ⟨i, t, hl, he⟩ := hd
  have hn' : n ∈ ((G.ver s).con i t).nodos := hn
  have heq := reanclar_eq ((G.ver s).con i t) au n donde c hu regla motivo hn' hau
  have hanc := reanclar_anclas ((G.ver s).con i t) au n donde c hu regla motivo hn' hau
  simp only at he
  refine ⟨?_, ⟨⟨n, donde, c, hu, regla, t⟩, ?_, rfl, rfl, rfl, rfl, rfl⟩, ?_⟩
  · intro x
    have hnod : (((G.ver s).con i t).reanclar au n donde c hu regla motivo).nodos =
        (G.ver s).nodos := by rw [heq]; rfl
    constructor
    · intro hx
      obtain ⟨y, hy, rfl⟩ := he.nodos_vuelta x hx
      rw [hnod] at hy; exact hy
    · intro hx
      exact he.nodos_ida x (by rw [hnod]; exact hx)
  · have hmem : (⟨n, donde, c, hu, regla, t⟩ : Ancla) ∈ (G.ver s').anclas :=
      (he.anclas _).mp (by rw [hanc]; simp [Grafo.con])
    refine anclaVigente_estricta (a := ⟨n, donde, c, hu, regla, t⟩) hmem ?_
    intro b hb _ hne
    have hb' := (he.anclas b).mpr hb
    rw [hanc] at hb'
    rcases List.mem_cons.mp hb' with x | x
    · exact absurd x hne
    · exact anclas_antes_de (g := (G.ver s).con i t) (t := t) hl.instante b x
  · intro hc
    exact reanclar_no_cambiado ((G.ver s).con i t) hl.instante au n donde c hu regla motivo hn'
      hau (cambiado_de he.igualSinCalculados.symm n hc)

/-- Lo comprobado queda dicho en el grafo: si comprobar el ancla vigente contesta "cambió" o
    "desapareció", después de notar el nodo queda como cambiado afuera y el reporte dice "se
    hizo". No depende de que la huella nueva sea distinta. Qué se sigue de eso no es de
    Anclaje. -/
theorem comprobado_queda_dicho (m : ModuloAnclaje W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (h : m.Cumple Dk G arb e) (w : W) (s : S)
    (au : Autor) (n : Ident) (an : Ancla) (hv : (G.ver s).anclaVigente n = some an)
    (hn : n ∈ (G.ver s).nodos)
    (hc : m.comprobar w an = .vio .desaparecio ∨ ∃ hu, m.comprobar w an = .vio (.cambio hu)) :
    (G.ver (m.notar w s au n).1).cambiado n ∧ (m.notar w s au n).2.resultado = .seHizo := by
  rcases hc with hc | ⟨hu, hc⟩
  · have ⟨hd, hr⟩ := h.nota_desaparicion w s au n an hv hc
    exact ⟨deja_cambiado G s _ au n none an hv hn hd, hr⟩
  · have ⟨hd, hr⟩ := h.nota_cambio w s au n an hu hv hc
    exact ⟨deja_cambiado G s _ au n (some hu) an hv hn hd, hr⟩

/-- Lo que la regla observa igual no es un cambio: comprobar contesta "igual", notar reporta
    "no hacía falta" y lo que se ve del grafo queda como estaba. Reemplaza a "la misma huella
    no es cambio", que decidía por la huella. -/
theorem igual_no_es_cambio (m : ModuloAnclaje W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (h : m.Cumple Dk G arb e) (w : W) (s : S)
    (au : Autor) (n : Ident) (an : Ancla) (r : String → String) (c : String)
    (hv : (G.ver s).anclaVigente n = some an) (hr : e.reglas an.regla = some r)
    (hh : hallar arb (Dk.leer w) an.donde = .hay c) (heq : r c = r an.contenido) :
    G.ver (m.notar w s au n).1 = G.ver s ∧ (m.notar w s au n).2.resultado = .noHaciaFalta :=
  h.nota_igual w s au n an hv ((h.igual_exacto w an).mpr ⟨r, c, hr, hh, heq⟩)

/-- La misma huella puede ser un cambio. Si la regla observa otra cosa, notar lo deja dicho
    y el nodo queda como cambiado afuera, coincida o no la huella con la del ancla. -/
theorem misma_huella_puede_ser_cambio (m : ModuloAnclaje W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (h : m.Cumple Dk G arb e) (w : W) (s : S)
    (au : Autor) (n : Ident) (an : Ancla) (r : String → String) (c : String)
    (hv : (G.ver s).anclaVigente n = some an) (hn : n ∈ (G.ver s).nodos)
    (hr : e.reglas an.regla = some r) (hh : hallar arb (Dk.leer w) an.donde = .hay c)
    (hne : r c ≠ r an.contenido) :
    (G.ver (m.notar w s au n).1).cambiado n ∧ (m.notar w s au n).2.resultado = .seHizo :=
  comprobado_queda_dicho m Dk G arb e h w s au n an hv hn
    (Or.inr ⟨_, (h.cambio_exacto w an _).mpr ⟨r, c, hr, hh, hne, rfl⟩⟩)

/-- Ningún "no se hizo" de Anclaje va sin su aviso. -/
theorem no_se_hizo_trae_aviso (m : ModuloAnclaje W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (h : m.Cumple Dk G arb e) (w : W) (s : S)
    (au : Autor) (n : Ident) (donde regla motivo : String) :
    ((m.anclar w s au donde regla).2.resultado = .noSeHizo →
      (m.anclar w s au donde regla).2.avisos ≠ []) ∧
    ((m.notar w s au n).2.resultado = .noSeHizo → (m.notar w s au n).2.avisos ≠ []) ∧
    ((m.reanclar w s au n donde regla motivo).2.resultado = .noSeHizo →
      (m.reanclar w s au n donde regla motivo).2.avisos ≠ []) :=
  ⟨(h.anclar_reporta w s au donde regla).no_callado, (h.notar_reporta w s au n).no_callado,
   (h.reanclar_reporta w s au n donde regla motivo).no_callado⟩

/-! ## Implementaciones tramposas que el contrato descarta -/

/-- El que ancla sin leer: si el ancla que deja en el nodo nuevo guarda un contenido que no
    es el de la parte, no cumple. -/
theorem anclar_sin_leer_no_cumple (m : ModuloAnclaje W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (w : W) (s : S) (au : Autor)
    (donde regla c : String) (r : String → String) (hau : au.esCalculo = false)
    (hr : e.reglas regla = some r) (hh : hallar arb (Dk.leer w) donde = .hay c)
    (hm : ∀ n an, n ∉ (G.ver s).nodos →
      (G.ver (m.anclar w s au donde regla).1).anclaVigente n = some an → an.contenido ≠ c) :
    ¬ m.Cumple Dk G arb e := by
  intro h
  obtain ⟨n, an, hn, _, _, hv, _, _, hc, _⟩ :=
    anclar_en_el_grafo m Dk G arb e h w s au donde regla c r hau hr hh
  exact hm n an hn hv hc

/-- El que nunca ancla: si deja el grafo igual cuando la parte está, la regla se conoce y el
    autor no es un cálculo, no cumple. Es el caso del concilio: antes cumplía, con un entorno
    que no reconocía ninguna dirección. -/
theorem nuncaAncla_no_cumple (m : ModuloAnclaje W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno) (w : W) (s : S) (au : Autor)
    (donde regla c : String) (r : String → String) (hau : au.esCalculo = false)
    (hr : e.reglas regla = some r) (hh : hallar arb (Dk.leer w) donde = .hay c)
    (hm : G.ver (m.anclar w s au donde regla).1 = G.ver s) : ¬ m.Cumple Dk G arb e := by
  intro h
  obtain ⟨n, _, hn, hn', _⟩ := anclar_en_el_grafo m Dk G arb e h w s au donde regla c r hau hr hh
  rw [hm] at hn'
  exact hn hn'

/-- El que nunca nota nada: si contesta siempre "igual", no cumple en cuanto una parte
    desaparece. -/
theorem nunca_nota_no_cumple (m : ModuloAnclaje W S) (Dk : PuertoDisco W) (G : ModuloGrafo S)
    (arb : ModuloArboles A P D) (e : Entorno)
    (hm : ∀ w an, m.comprobar w an = .vio .igual) (w : W) (an : Ancla)
    (hh : hallar arb (Dk.leer w) an.donde = .noHay) : ¬ m.Cumple Dk G arb e := by
  intro h
  have := (h.desaparecio_exacto w an).mpr hh
  rw [hm] at this
  cases this

/-! ## El contrato se puede cumplir -/

/-- Comprobar, en la implementación de referencia. -/
def comprobarRef (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (af : Afuera) (an : Ancla) :
    Vista Comprobacion :=
  match hallar arb af an.donde with
  | .noHay => .vio .desaparecio
  | .noPude mo => .noSeMiro (Aviso.falla "ancla.sin_mirar" an.donde mo) []
  | .hay c =>
    match e.reglas an.regla with
    | some r => if r c = r an.contenido then .vio .igual else .vio (.cambio (res (r c)))
    | none => .noSeMiro (Aviso.noMire "ancla.regla" an.regla "no se conoce la regla de lectura") []

/-- Anclar, en la implementación de referencia. -/
def anclarRef (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (af : Afuera) (s : GrafoBien)
    (au : Autor) (donde regla : String) : GrafoBien × Reporte :=
  match e.reglas regla with
  | none => (s, .noSeHizo (Aviso.de "ancla.regla" regla
      "no se ancló: no se conoce la regla de lectura" .adentro))
  | some r =>
    match hallar arb af donde with
    | .noHay => (s, .noSeHizo (Aviso.de "ancla.sin_parte" donde
        "no se ancló: la parte no está" .estadoDeAfuera))
    | .noPude mo => (s, .noSeHizo (Aviso.falla "ancla.sin_mirar" donde mo))
    | .hay c =>
      if au.esCalculo = true then
        (s, .noSeHizo (Aviso.de "ancla.autor" donde "no se ancló: un cálculo no ancla" .adentro))
      else
        (⟨s.val.anclar au donde c (res (r c)) regla,
          pasoAncla_bien _ s.property (.anclar au donde c (res (r c)) regla)⟩, .hecho)

/-- Notar un cambio, en la implementación de referencia. -/
def notarRef (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (af : Afuera) (s : GrafoBien)
    (au : Autor) (n : Ident) : GrafoBien × Reporte :=
  match s.val.anclaVigente n with
  | none => (s, .noSeHizo (Aviso.de "ancla.sin_ancla" "nodo"
      "no se comprobó: el nodo no tiene ancla" .adentro))
  | some an =>
    match comprobarRef arb e res af an with
    | .vio .igual => (s, .noHaciaFalta)
    | .vio (.cambio hu) =>
      (⟨s.val.notarCambio au n (some hu), pasoAncla_bien _ s.property (.notarCambio au n _)⟩,
        .hecho)
    | .vio .desaparecio =>
      (⟨s.val.notarCambio au n none, pasoAncla_bien _ s.property (.notarCambio au n _)⟩, .hecho)
    | .noSeMiro a _ =>
      (s, .noSeHizo (Aviso.de "ancla.sin_mirar" a.sujeto ("no se comprobó. " ++ a.que) a.origen))

/-- Anclar de nuevo, en la implementación de referencia. -/
def reanclarRef (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (af : Afuera) (s : GrafoBien)
    (au : Autor) (n : Ident) (donde regla motivo : String) : GrafoBien × Reporte :=
  match e.reglas regla with
  | none => (s, .noSeHizo (Aviso.de "ancla.regla" regla
      "no se ancló de nuevo: no se conoce la regla de lectura" .adentro))
  | some r =>
    match hallar arb af donde with
    | .noHay => (s, .noSeHizo (Aviso.de "ancla.sin_parte" donde
        "no se ancló de nuevo: la parte no está" .estadoDeAfuera))
    | .noPude mo => (s, .noSeHizo (Aviso.falla "ancla.sin_mirar" donde mo))
    | .hay c =>
      if n ∈ s.val.nodos ∧ au.esCalculo = false then
        (⟨s.val.reanclar au n donde c (res (r c)) regla motivo,
          pasoAncla_bien _ s.property (.reanclar au n donde c (res (r c)) regla motivo)⟩,
          .hecho)
      else
        (s, .noSeHizo (Aviso.de "ancla.autor" donde
          "no se ancló de nuevo: el nodo no existe, o el autor es un cálculo" .adentro))

/-- La implementación de referencia: hace lo que el contrato dice, sobre cualquier Árboles. -/
def referencia (Dk : PuertoDisco W) (arb : ModuloArboles A P D) (e : Entorno)
    (res : String → Nat) : ModuloAnclaje W GrafoBien :=
  { resumen := res
    anclar := fun w => anclarRef arb e res (Dk.leer w)
    comprobar := fun w => comprobarRef arb e res (Dk.leer w)
    notar := fun w => notarRef arb e res (Dk.leer w)
    reanclar := fun w => reanclarRef arb e res (Dk.leer w) }

/-- En la referencia, lo que deja una operación del modelo es exactamente eso. -/
theorem deja_ref (s : GrafoBien) (f : Grafo → Grafo) (b : (f s.val).Bien) :
    ModuloGrafo.referencia.Deja s ⟨f s.val, b⟩ f :=
  ⟨s.val.siguiente, s.val.reloj, s.property.libre, Grafo.Equiv.refl _⟩

theorem comprobarRef_igual (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (af : Afuera)
    (an : Ancla) : comprobarRef arb e res af an = .vio .igual ↔
    ∃ r c, e.reglas an.regla = some r ∧ hallar arb af an.donde = .hay c ∧
      r c = r an.contenido := by
  simp only [comprobarRef]
  cases hh : hallar arb af an.donde with
  | noHay => simp
  | noPude mo => simp
  | hay c =>
    cases hr : e.reglas an.regla with
    | none => simp
    | some r =>
      simp only
      split
      · rename_i heq; simp [heq]
      · rename_i heq; simp [heq]

theorem comprobarRef_cambio (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (af : Afuera)
    (an : Ancla) (x : Nat) : comprobarRef arb e res af an = .vio (.cambio x) ↔
    ∃ r c, e.reglas an.regla = some r ∧ hallar arb af an.donde = .hay c ∧
      r c ≠ r an.contenido ∧ x = res (r c) := by
  simp only [comprobarRef]
  cases hh : hallar arb af an.donde with
  | noHay => simp
  | noPude mo => simp
  | hay c =>
    cases hr : e.reglas an.regla with
    | none => simp
    | some r =>
      simp only
      split
      · rename_i heq; simp [heq]
      · rename_i heq
        simp only [Vista.vio.injEq, Comprobacion.cambio.injEq, Option.some.injEq,
          Lectura.hay.injEq]
        constructor
        · intro hx; exact ⟨r, c, rfl, rfl, heq, hx.symm⟩
        · rintro ⟨r', c', rfl, rfl, _, hx⟩; exact hx.symm

theorem comprobarRef_desaparecio (arb : ModuloArboles A P D) (e : Entorno) (res : String → Nat) (af : Afuera)
    (an : Ancla) : comprobarRef arb e res af an = .vio .desaparecio ↔
    hallar arb af an.donde = .noHay := by
  simp only [comprobarRef]
  cases hh : hallar arb af an.donde with
  | noHay => simp
  | noPude mo => simp
  | hay c =>
    cases hr : e.reglas an.regla with
    | none => simp
    | some r => simp only; split <;> simp

theorem referencia_cumple (Dk : PuertoDisco W) (arb : ModuloArboles A P D) (e : Entorno)
    (res : String → Nat) :
    (referencia Dk arb e res).Cumple Dk ModuloGrafo.referencia arb e :=
  { ancla_lo_visto := fun w s au donde regla r c hr hh hau => by
      have : (referencia Dk arb e res).anclar w s au donde regla =
          (⟨s.val.anclar au donde c (res (r c)) regla,
            pasoAncla_bien _ s.property (.anclar au donde c (res (r c)) regla)⟩, .hecho) := by
        simp [referencia, anclarRef, hr, hh, hau]
      rw [this]
      exact ⟨⟨s.val.siguiente, s.val.reloj, s.property.libre, Grafo.Equiv.refl _⟩, rfl⟩
    no_ancla_a_ciegas := fun w s au donde regla hx => by
      simp only [referencia, anclarRef]
      cases hr : e.reglas regla with
      | none => exact ⟨rfl, rfl⟩
      | some r =>
        cases hh : hallar arb (Dk.leer w) donde with
        | noHay => exact ⟨rfl, rfl⟩
        | noPude mo => exact ⟨rfl, rfl⟩
        | hay c =>
          cases hau : au.esCalculo with
          | true => exact ⟨rfl, rfl⟩
          | false =>
            rcases hx with hx | hx | hx
            · rw [hr] at hx; cases hx
            · exact absurd hh (hx c)
            · rw [hau] at hx; cases hx
    anclar_reporta := fun w s au donde regla => by
      simp only [referencia, anclarRef]
      split
      · exact Reporte.noSeHizo_bien _ (by simp [Aviso.de])
      · split
        · exact Reporte.noSeHizo_bien _ (by simp [Aviso.de])
        · exact Reporte.noSeHizo_bien _ (Aviso.falla_dice _ _ _)
        · split
          · exact Reporte.noSeHizo_bien _ (by simp [Aviso.de])
          · exact Reporte.hecho_bien
    igual_exacto := fun w => comprobarRef_igual arb e res (Dk.leer w)
    cambio_exacto := fun w => comprobarRef_cambio arb e res (Dk.leer w)
    desaparecio_exacto := fun w => comprobarRef_desaparecio arb e res (Dk.leer w)
    nota_cambio := fun w s au n an hu hv hc => by
      have hv' : s.val.anclaVigente n = some an := hv
      have hc' : comprobarRef arb e res (Dk.leer w) an = .vio (.cambio hu) := hc
      have : (referencia Dk arb e res).notar w s au n =
          (⟨s.val.notarCambio au n (some hu),
            pasoAncla_bien _ s.property (.notarCambio au n (some hu))⟩, .hecho) := by
        simp [referencia, notarRef, hv', hc']
      rw [this]
      exact ⟨⟨s.val.siguiente, s.val.reloj, s.property.libre, Grafo.Equiv.refl _⟩, rfl⟩
    nota_desaparicion := fun w s au n an hv hc => by
      have hv' : s.val.anclaVigente n = some an := hv
      have hc' : comprobarRef arb e res (Dk.leer w) an = .vio .desaparecio := hc
      have : (referencia Dk arb e res).notar w s au n =
          (⟨s.val.notarCambio au n none,
            pasoAncla_bien _ s.property (.notarCambio au n none)⟩, .hecho) := by
        simp [referencia, notarRef, hv', hc']
      rw [this]
      exact ⟨⟨s.val.siguiente, s.val.reloj, s.property.libre, Grafo.Equiv.refl _⟩, rfl⟩
    nota_igual := fun w s au n an hv hc => by
      have hv' : s.val.anclaVigente n = some an := hv
      have hc' : comprobarRef arb e res (Dk.leer w) an = .vio .igual := hc
      simp [referencia, notarRef, hv', hc', Reporte.noHaciaFalta]
    nota_sin_mirar := fun w s au n an a as hv hc => by
      have hv' : s.val.anclaVigente n = some an := hv
      have hc' : comprobarRef arb e res (Dk.leer w) an = .noSeMiro a as := hc
      simp [referencia, notarRef, hv', hc', Reporte.noSeHizo]
    nota_sin_ancla := fun w s au n hv => by
      have hv' : s.val.anclaVigente n = none := hv
      simp [referencia, notarRef, hv', Reporte.noSeHizo]
    notar_reporta := fun w s au n => by
      simp only [referencia, notarRef]
      split
      · exact Reporte.noSeHizo_bien _ (by simp [Aviso.de])
      · split
        · exact Reporte.noHaciaFalta_bien
        · exact Reporte.hecho_bien
        · exact Reporte.hecho_bien
        · exact Reporte.noSeHizo_bien _ (texto_lleno _ _ (by decide))
    reancla_lo_visto := fun w s au n donde regla motivo r c hr hh hau hn => by
      have hn' : n ∈ s.val.nodos := hn
      have : (referencia Dk arb e res).reanclar w s au n donde regla motivo =
          (⟨s.val.reanclar au n donde c (res (r c)) regla motivo,
            pasoAncla_bien _ s.property
              (.reanclar au n donde c (res (r c)) regla motivo)⟩, .hecho) := by
        simp [referencia, reanclarRef, hr, hh, hau, hn']
      rw [this]
      exact ⟨⟨s.val.siguiente, s.val.reloj, s.property.libre, Grafo.Equiv.refl _⟩, rfl⟩
    no_reancla_a_ciegas := fun w s au n donde regla motivo hx => by
      simp only [referencia, reanclarRef]
      cases hr : e.reglas regla with
      | none => exact ⟨rfl, rfl⟩
      | some r =>
        cases hh : hallar arb (Dk.leer w) donde with
        | noHay => exact ⟨rfl, rfl⟩
        | noPude mo => exact ⟨rfl, rfl⟩
        | hay c =>
          simp only
          split
          · rename_i hc
            rcases hx with hx | hx | hx | hx
            · rw [hr] at hx; cases hx
            · exact absurd hh (hx c)
            · rw [hc.2] at hx; cases hx
            · exact absurd hc.1 hx
          · exact ⟨rfl, rfl⟩
    reanclar_reporta := fun w s au n donde regla motivo => by
      simp only [referencia, reanclarRef]
      split
      · exact Reporte.noSeHizo_bien _ (by simp [Aviso.de])
      · split
        · exact Reporte.noSeHizo_bien _ (by simp [Aviso.de])
        · exact Reporte.noSeHizo_bien _ (Aviso.falla_dice _ _ _)
        · split
          · exact Reporte.hecho_bien
          · exact Reporte.noSeHizo_bien _ (by simp [Aviso.de]) }

/-! ## El caso del concilio: huella constante y comparar solo huellas -/

/-- Una implementación que compara solo huellas. Es la de referencia, salvo `comprobar`. -/
def soloHuella (Dk : PuertoDisco W) (arb : ModuloArboles A P D) (e : Entorno)
    (res : String → Nat) : ModuloAnclaje W GrafoBien :=
  { referencia Dk arb e res with
    comprobar := fun w an =>
      match hallar arb (Dk.leer w) an.donde, e.reglas an.regla with
      | .noHay, _ => .vio .desaparecio
      | .hay c, some r =>
        if res (r c) = an.huella then .vio .igual else .vio (.cambio (res (r c)))
      | _, _ => .noSeMiro (Aviso.noMire "ancla.sin_mirar" an.donde "no se pudo comprobar") [] }

/-- Con un resumen que da siempre lo mismo, comparar solo huellas no cumple: basta una parte
    cuyo contenido observado cambió. La huella "cambia si el contenido cambia", y esta no. -/
theorem soloHuella_no_cumple (Dk : PuertoDisco W) (arb : ModuloArboles A P D) (e : Entorno)
    (res : String → Nat) (k : Nat) (hk : ∀ s, res s = k) (w : W)
    (donde regla visto ahora : String) (r : String → String) (hr : e.reglas regla = some r)
    (hh : hallar arb (Dk.leer w) donde = .hay ahora) (hd : r ahora ≠ r visto) :
    ¬ (soloHuella Dk arb e res).Cumple Dk ModuloGrafo.referencia arb e := by
  intro h
  have hi : (soloHuella Dk arb e res).comprobar w ⟨0, donde, visto, k, regla, 0⟩ =
      .vio .igual := by
    simp [soloHuella, hh, hr, hk]
  obtain ⟨r', c', hr', hc', heq⟩ := (h.igual_exacto w _).mp hi
  simp only at hr' hc' heq
  rw [hr] at hr'; cases hr'
  rw [hh] at hc'; cases hc'
  exact hd heq

/-- Un entorno de ejemplo: una sola regla, mirar el texto tal cual. -/
def entornoLiteral : Entorno := { reglas := fun _ => some id }

/-- Un disco en que toda fuente dice "b". -/
def discoB : Disco := { contenido := fun _ => .hay "b", negado := fun _ => none }

/-- El caso existe: sobre el puerto de disco de referencia y el árbol de una sola parte, con
    un resumen constante, comparar solo huellas no cumple. La fuente decía "a" y ahora dice
    "b". -/
theorem soloHuella_no_cumple_ejemplo :
    ¬ (soloHuella PuertoDisco.referencia ModuloArboles.unaParte entornoLiteral
        (fun _ => 0)).Cumple PuertoDisco.referencia ModuloGrafo.referencia
      ModuloArboles.unaParte entornoLiteral :=
  soloHuella_no_cumple PuertoDisco.referencia ModuloArboles.unaParte entornoLiteral (fun _ => 0)
    0 (fun _ => rfl) discoB "f" "literal" "a" "b" id rfl rfl (by decide)

/-!
## Abierto

- **Candidatos.** Si la dirección ya no nombra la parte, se podría ofrecer partes de otra
  dirección con la misma huella. Si se agrega, entran como hechos propuestos y nunca
  reconectan (JP: "la reconexión es consecuencia de un anclaje nuevo"). No está en el
  contrato.
- **Releer y reapuntar** como dos operaciones (kimun) o una (aquí).
- **Si lo de afuera vuelve a lo que se vio** (decisión pendiente 15): comprobar contesta
  "igual", notar reporta "no hacía falta", y el cambio que se había notado antes sigue dicho.
- **Quién firma lo que nota un sensor** (decisión pendiente 4): aquí el autor llega de quien
  pide notar.
- **Quién pide comprobar, y cuándo.** Nadie lo declara. Sin eso, "nunca comprobado" y
  "comprobado igual" se ven igual desde Sostén.
- **Un ancla a algo que no es un archivo** (el resultado de ejecutar algo):
  `docs/spec/abiertos/hooks.md`.
- **Juntar** varios anclajes que dicen lo mismo no es de este módulo.
-/

end ModuloAnclaje

end SldbSpec
