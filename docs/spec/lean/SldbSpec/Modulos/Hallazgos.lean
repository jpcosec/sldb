/-
  Contrato del módulo Errores y hallazgos.

  `docs/spec/mecanismos/modulos.md`: "Errores y hallazgos compartidos es del kernel. Es el
  vocabulario con que cualquier módulo dice que algo falló o que algo cambió."

  Es solo lenguaje: valores que un módulo entrega. No guarda nada, no habla con afuera y no
  conoce el grafo. Fija cuatro cosas:

  1. Todo hallazgo tiene una clase: esperado, reparable o error
     (`docs/spec/mecanismos/estado-y-git.md`, "Propuesta"; ahí la primera se llama "hecho").
  2. Lo esperable nunca frena, y un error dice cómo se repara (misma página, "La regla").
  3. Una operación que no se hizo lo dice, y no queda a medias (`Operaciones.lean`: "una
     operación que no cumple su condición no hace nada").
  4. Una lectura que no miró todo lo dice, y dice por qué (principio 8).

  5. El vocabulario base de todo el kernel: la lectura de tres casos (`Lectura`), el alcance de
     una respuesta (`Alcance`, `Respuesta`), qué es una respuesta honesta, y cómo termina una
     operación (`Resultado`, `Reporte`). Todos los módulos usan estos y no definen los suyos.

  No importa nada: ni el grafo ni ningún otro módulo.
-/
namespace SldbSpec

/-! ## El vocabulario base -/

/-- Lo que se contesta cuando se pide leer algo. Son tres casos y no dos: "no hay" es
    distinto de "no pude mirar" (principio 8), y "no pude" dice por qué. Es la única lectura
    de tres casos del kernel: la usan los puertos, Anclaje y Proyección. -/
inductive Lectura (α : Type) where
  | hay (x : α)
  | noHay
  | noPude (motivo : String)
  deriving DecidableEq, Repr

/-- Lo que un puerto contesta cuando se le pide escribir. -/
inductive Escritura where
  | listo
  | noPude (motivo : String)
  deriving DecidableEq, Repr

/-- Hasta dónde miró una consulta. -/
inductive Alcance where
  | todo                              -- miró todo lo que la pregunta pedía
  | parte (falto : List String)       -- miró una parte, y dice qué faltó
  | nada (porque : List String)       -- no pudo mirar, y dice por qué
  deriving DecidableEq, Repr

/-- Una respuesta: lo que encontró y hasta dónde miró. No se puede construir una respuesta
    sin decir el alcance. -/
structure Respuesta (α : Type) where
  hallado : List α
  alcance : Alcance
  deriving Repr

/-- Una respuesta honesta respecto de lo que se preguntó (`P`): no inventa, si dice que miró
    todo no se le escapó nada, y si no pudo mirar no entrega nada. Es la única definición de
    "honesta" o "fiel" del kernel: la usan Consulta y Sostén.

    Esto no impide ser evasivo: responder siempre "no pude mirar" es honesto. Cuándo hay
    obligación de mirar lo dice el contrato de cada módulo. -/
structure Respuesta.Honesta {α : Type} (r : Respuesta α) (P : α → Prop) : Prop where
  no_inventa : ∀ x, x ∈ r.hallado → P x
  todo_es_todo : r.alcance = .todo → ∀ x, P x → x ∈ r.hallado
  nada_es_nada : ∀ p, r.alcance = .nada p → r.hallado = []

/-- Juntar dos alcances: lo que faltó en cualquiera de los dos falta en el cruce, y no
    depende del orden en que se pregunte. -/
def Alcance.junta : Alcance → Alcance → Alcance
  | .todo, .todo => .todo
  | .nada p, .nada q => .nada (p ++ q)
  | .nada p, .parte q => .nada (p ++ q)
  | .parte p, .nada q => .nada (p ++ q)
  | .nada p, .todo => .nada p
  | .todo, .nada q => .nada q
  | .parte p, .parte q => .parte (p ++ q)
  | .parte p, .todo => .parte p
  | .todo, .parte q => .parte q

/-- El cruce dice que miró todo solo si los dos miraron todo. -/
theorem junta_todo (x y : Alcance) : x.junta y = .todo ↔ x = .todo ∧ y = .todo := by
  cases x <;> cases y <;> simp [Alcance.junta]

/-- Si alguno de los dos no pudo mirar, el cruce no pudo mirar, en cualquier orden. -/
theorem junta_nada (x y : Alcance) (h : (∃ p, x = .nada p) ∨ (∃ p, y = .nada p)) :
    ∃ p, x.junta y = .nada p := by
  rcases h with ⟨p, rfl⟩ | ⟨p, rfl⟩
  · cases y <;> exact ⟨_, rfl⟩
  · cases x <;> exact ⟨_, rfl⟩

/-- La clase de alcance que resulta no depende del orden en que se pregunte. Las causas son
    las mismas, en otro orden: como listas no son iguales, y por eso el teorema habla de la
    clase y no de la igualdad. -/
theorem junta_no_depende_del_orden (x y : Alcance) :
    (x.junta y = .todo ↔ y.junta x = .todo) ∧
    ((∃ p, x.junta y = .nada p) ↔ (∃ p, y.junta x = .nada p)) ∧
    ((∃ p, x.junta y = .parte p) ↔ (∃ p, y.junta x = .parte p)) := by
  cases x <;> cases y <;> simp [Alcance.junta]


/-! ## El hallazgo -/

/-- La clase de un hallazgo (`estado-y-git.md`):
    - esperado: "se registra y no detiene nada". En esa página se llama "hecho"; aquí no,
      para no confundirlo con `Hecho` de `Basico.lean`.
    - reparable: "sldb lo arregla solo la primera vez que lo ve, y deja dicho que lo hizo".
    - error: "detiene la operación que lo encontró, y solo esa". -/
inductive Clase where
  | esperado
  | reparable
  | error
  deriving DecidableEq, Repr

/-- De dónde sale un hallazgo.
    - estadoDeAfuera: cómo están las cosas afuera. Un puerto contestó "hay esto" o "no hay".
    - falla: un puerto contestó "no pude".
    - adentro: algo del grafo o del store no calza.

    DECISIÓN PENDIENTE (propuesta del coordinador, 2026-11-30): que exista este dato. Sirve
    para fijar un piso sin poner nombres de estados en el núcleo. Ver `Cumple.piso`. -/
inductive Origen where
  | estadoDeAfuera
  | falla
  | adentro
  deriving DecidableEq, Repr

/-- Un texto que no está vacío. -/
structure TextoLleno where
  texto : String
  lleno : texto ≠ ""

/-- Lo que cada clase obliga a decir. No se puede construir un error sin decir cómo se
    repara (`estado-y-git.md`, regla 3), ni un reparable sin decir cómo se repara a mano si
    el arreglo falla. Un esperado que sale de un arreglo dice qué se arregló. -/
inductive Detalle where
  | esperado (reparado : Option TextoLleno)
  | reparable (aMano : TextoLleno)
  | error (comoSeRepara : TextoLleno)

def Detalle.clase : Detalle → Clase
  | .esperado _ => .esperado
  | .reparable _ => .reparable
  | .error _ => .error

/-- Un hallazgo. `codigo` es un nombre estable; `sujeto`, de qué se habla; `que`, qué pasó.
    `noMirado` dice qué quedó sin mirar por esto, si algo quedó. Es aparte de la clase: un
    store enlazado que no está es esperado y aun así deja algo sin mirar. -/
structure Hallazgo where
  codigo : String
  sujeto : String
  que : String
  origen : Origen
  detalle : Detalle
  noMirado : Option String

def Hallazgo.clase (h : Hallazgo) : Clase := h.detalle.clase

/-- Hay al menos un error. -/
def tieneError (hs : List Hallazgo) : Prop := ∃ h ∈ hs, h.clase = .error

/-! ## Clasificar -/

/-- Lo que la política del store dice de un estado. -/
inductive Veredicto where
  | esperado
  | reparable (aMano : TextoLleno)
  | error (comoSeRepara : TextoLleno)

def Veredicto.detalle : Veredicto → Detalle
  | .esperado => .esperado none
  | .reparable a => .reparable a
  | .error c => .error c

def Veredicto.clase (v : Veredicto) : Clase := v.detalle.clase

/-- El veredicto de la política, corregido por los dos límites del contrato (`Cumple.piso`
    y `Cumple.solo_rehacible`). Es lo que usa la instancia de referencia. -/
def Veredicto.conLimites : Veredicto → (afuera : Bool) → (rehacible : Bool) → Detalle
  | .esperado, _, _ => .esperado none
  | .error _, true, _ => .esperado none
  | .error c, false, _ => .error c
  | .reparable a, _, true => .reparable a
  | .reparable _, true, false => .esperado none
  | .reparable a, false, false => .error a

/-- La política: la clasificación de cada estado, que el módulo recibe como dato
    (`estado-y-git.md`: "escribirlo donde se declara la política del store"). `E` son los
    estados que un proyecto nombra. El módulo no trae ninguno. -/
abbrev Politica (E : Type) := E → Veredicto

/-- Lo que un módulo encontró, antes de clasificarlo. `rehacible` dice si lo encontrado es
    algo que se puede rehacer (caché, lo calculado). -/
structure Encontrado (E : Type) where
  estado : E
  origen : Origen
  rehacible : Bool
  codigo : String
  sujeto : String
  que : String
  noMirado : Option String
  deriving DecidableEq, Repr

/-- Cómo terminó una operación. "No hacía falta" no es un error: es `notarCambio` con la
    misma huella. -/
inductive Resultado where
  | seHizo
  | noHaciaFalta
  | noSeHizo
  deriving DecidableEq, Repr

/-! ## Lo que un módulo informa, sin clasificar

  La clase de un hallazgo la pone la política del store, que es de afuera. Por eso un módulo
  del kernel no clasifica: arma un aviso con el nombre del estado, de qué se habla, qué pasó,
  de dónde sale y qué quedó sin mirar. Clasificar es de quien expone la operación
  (`ModuloHallazgos.exponer`).
-/

/-- Un aviso: un hallazgo sin clase. El estado va por su nombre. -/
abbrev Aviso := Encontrado String

/-- Un aviso de algo que pasó adentro o que se vio afuera. -/
def Aviso.de (codigo sujeto que : String) (origen : Origen) : Aviso :=
  { estado := codigo, origen := origen, rehacible := false, codigo := codigo, sujeto := sujeto,
    que := que, noMirado := none }

/-- El aviso de un puerto que contestó "no pude". Lo arma el módulo que llamó al puerto. -/
def Aviso.falla (codigo sujeto motivo : String) : Aviso :=
  Aviso.de codigo sujeto ("no pude: " ++ motivo) .falla

theorem texto_lleno (a b : String) (h : a ≠ "") : a ++ b ≠ "" := by
  intro e
  have hl := congrArg String.length e
  rw [String.length_append] at hl
  have : a.length = 0 := by
    have : a.length + b.length = 0 := hl
    omega
  exact h (String.length_eq_zero_iff.mp this)

theorem Aviso.falla_dice (codigo sujeto motivo : String) :
    (Aviso.falla codigo sujeto motivo).que ≠ "" :=
  texto_lleno _ _ (by decide)

/-- Lo que una operación de un módulo informa: cómo terminó, y sus avisos. -/
structure Reporte where
  resultado : Resultado
  avisos : List Aviso

/-- Un reporte bien hecho: todo aviso dice qué pasó, y nunca hay un "no se hizo" sin al menos
    un aviso. -/
structure Reporte.Bien (r : Reporte) : Prop where
  con_texto : ∀ a ∈ r.avisos, a.que ≠ ""
  no_callado : r.resultado = .noSeHizo → r.avisos ≠ []

def Reporte.hecho : Reporte := ⟨.seHizo, []⟩
def Reporte.noHaciaFalta : Reporte := ⟨.noHaciaFalta, []⟩
def Reporte.noSeHizo (a : Aviso) : Reporte := ⟨.noSeHizo, [a]⟩

theorem Reporte.hecho_bien : Reporte.hecho.Bien :=
  { con_texto := fun _ h => (by cases h), no_callado := fun h => (by cases h) }

theorem Reporte.noHaciaFalta_bien : Reporte.noHaciaFalta.Bien :=
  { con_texto := fun _ h => (by cases h), no_callado := fun h => (by cases h) }

theorem Reporte.noSeHizo_bien (a : Aviso) (h : a.que ≠ "") : (Reporte.noSeHizo a).Bien :=
  { con_texto := fun x hx => (by simp [Reporte.noSeHizo] at hx; rw [hx]; exact h)
    no_callado := fun _ => (by simp [Reporte.noSeHizo]) }

/-- Lo que un alcance dice que quedó sin mirar. -/
def Alcance.faltantes : Alcance → List String
  | .todo => []
  | .parte falto => falto
  | .nada porque => porque

/-- Lo que una lectura de un módulo entrega: la respuesta y sus avisos, sin clasificar. -/
structure Mirada (α : Type) where
  respuesta : Respuesta α
  avisos : List Aviso

/-- Una mirada bien hecha: lo que faltó tiene su aviso, y si un aviso dejó algo sin mirar la
    respuesta no dice que miró todo. -/
structure Mirada.Bien {α : Type} (m : Mirada α) : Prop where
  explicado : ∀ x ∈ m.respuesta.alcance.faltantes, ∃ a ∈ m.avisos, a.noMirado = some x
  limitado : (∃ a ∈ m.avisos, a.noMirado.isSome = true) → m.respuesta.alcance ≠ .todo

/-- Una respuesta con un aviso por cada cosa que su alcance dice que faltó. -/
def Mirada.de {α : Type} (codigo : String) (r : Respuesta α) : Mirada α :=
  { respuesta := r
    avisos := r.alcance.faltantes.map (fun f =>
      { Aviso.de codigo f ("quedó sin mirar: " ++ f) .adentro with noMirado := some f }) }

theorem Mirada.de_bien {α : Type} (codigo : String) (r : Respuesta α) :
    (Mirada.de codigo r).Bien := by
  constructor
  · intro x hx
    exact ⟨_, List.mem_map.mpr ⟨x, hx, rfl⟩, rfl⟩
  · rintro ⟨a, ha, _⟩ ht
    have ht' : r.alcance = .todo := ht
    simp [Mirada.de, ht', Alcance.faltantes] at ha

/-- La lectura de un solo valor: se vio, o no se pudo mirar. "No se pudo mirar" no se puede
    construir sin al menos un aviso que diga por qué. Es el único "no se pudo mirar" del
    kernel: lo usan evaluar una condición (Consulta), el estado de un nodo (Sostén), comprobar
    (Anclaje) y editar (Proyección). -/
inductive Vista (α : Type) where
  | vio (a : α)
  | noSeMiro (aviso : Aviso) (mas : List Aviso)
  deriving DecidableEq, Repr

/-- El aviso de quien no miró, con su porqué. -/
def Aviso.noMire (codigo sujeto porque : String) : Aviso :=
  Aviso.de codigo sujeto ("no se pudo mirar: " ++ porque) .adentro

/-- Los avisos de una vista. -/
def Vista.avisos {α : Type} : Vista α → List Aviso
  | .vio _ => []
  | .noSeMiro a as => a :: as

/-- Una vista, como mirada: lo visto con alcance "todo", o nada con sus avisos. -/
def Vista.mirada {α : Type} : Vista α → Mirada α
  | .vio a => ⟨⟨[a], .todo⟩, []⟩
  | .noSeMiro a as =>
    ⟨⟨[], .nada ((a :: as).map (·.que))⟩,
     (a :: as).map (fun x => { x with noMirado := some x.que })⟩

theorem Vista.mirada_bien {α : Type} (v : Vista α) : v.mirada.Bien := by
  cases v with
  | vio a =>
    constructor
    · intro x hx; cases hx
    · rintro ⟨_, h, _⟩; cases h
  | noSeMiro a as =>
    constructor
    · intro x hx
      obtain ⟨y, hy, e⟩ := List.mem_map.mp hx
      exact ⟨_, List.mem_map.mpr ⟨y, hy, rfl⟩, by simp [e]⟩
    · intro _ h; cases h

/-- Ningún "no se pudo mirar" queda sin aviso. -/
theorem Vista.sin_aviso_es_visto {α : Type} (v : Vista α) (h : v.avisos = []) :
    ∃ a, v = .vio a := by
  cases v with
  | vio a => exact ⟨a, rfl⟩
  | noSeMiro a as => cases h

/-! ## El informe de una operación -/

/-- Lo que una operación informa. -/
structure Informe where
  resultado : Resultado
  hallazgos : List Hallazgo

/-- Un informe bien hecho. -/
structure Informe.Bien (i : Informe) : Prop where
  /-- Nunca hay un "no se hizo" callado: trae al menos un hallazgo que dice por qué, de
      cualquier clase. No tiene que ser un error: un choque al editar es "no se hizo" por
      cómo están las cosas afuera, y eso nunca es un error (`Cumple.piso`). -/
  no_callado : i.resultado = .noSeHizo → ∃ h ∈ i.hallazgos, h.que ≠ ""
  /-- Y un error detiene la operación que lo encontró. -/
  error_detiene : tieneError i.hallazgos → i.resultado = .noSeHizo

/-- Una operación que informa, sobre un estado cualquiera `S`. -/
abbrev Informada (S : Type) := S → S × Informe

/-- Una operación honesta: informa bien, y si no se hizo deja todo como estaba. No queda a
    medias.

    Lo que esto no ve: una operación que dice "se hizo" y no hizo lo que debía. Eso lo fija el
    contrato de cada módulo (en Grafo, `fiel`). -/
structure Informada.Honesta {S : Type} (f : Informada S) : Prop where
  informa_bien : ∀ s, (f s).2.Bien
  todo_o_nada : ∀ s, (f s).2.resultado ≠ .seHizo → (f s).1 = s

/-- Si una operación honesta encuentra un error, no cambia nada. -/
theorem error_no_cambia {S : Type} (f : Informada S) (h : f.Honesta) (s : S)
    (e : tieneError (f s).2.hallazgos) : (f s).1 = s := by
  apply h.todo_o_nada
  rw [(h.informa_bien s).error_detiene e]
  intro x; cases x

/-- Si una operación honesta cambió algo, se hizo y no trae ningún error. -/
theorem cambio_es_sin_error {S : Type} (f : Informada S) (h : f.Honesta) (s : S)
    (c : (f s).1 ≠ s) : (f s).2.resultado = .seHizo ∧ ¬ tieneError (f s).2.hallazgos := by
  refine ⟨Classical.byContradiction (fun n => c (h.todo_o_nada s n)), ?_⟩
  intro e
  exact c (error_no_cambia f h s e)

/-- Una operación tramposa: cambia el estado y dice que no se hizo, sin decir por qué. -/
def aMedias : Informada Nat := fun n => (n + 1, ⟨.noSeHizo, []⟩)

theorem aMedias_no_es_honesta : ¬ aMedias.Honesta := by
  intro h
  have a := h.todo_o_nada 0 (by simp [aMedias])
  simp [aMedias] at a

/-! ## Juntar informes -/

/-- Varios informes juntos: el resultado de cada operación, en orden, y todos los
    hallazgos. -/
structure Conjunto where
  resultados : List Resultado
  hallazgos : List Hallazgo

/-! ## Atender un reparable -/

/-- Un arreglo, que entrega quien encontró el problema: cómo se comprueba si el problema
    está, cómo se intenta arreglar (`none` es que falló) y qué dice haber hecho. -/
structure Reparacion (S : Type) where
  detecta : S → Bool
  arregla : S → Option S
  dice : TextoLleno

/-- El arreglo sirvió: dio un estado nuevo, ahí el problema ya no está, y lo que no es caché
    quedó igual. `fuera` es lo que no es caché: lo declarado y lo observado. -/
def Reparacion.sirve {S F : Type} (r : Reparacion S) (fuera : S → F) (s s' : S) : Prop :=
  r.arregla s = some s' ∧ r.detecta s' = false ∧ fuera s' = fuera s

/-! ## El módulo -/

/-- Las operaciones del módulo. -/
structure ModuloHallazgos where
  /-- Clasificar lo encontrado con la política. -/
  clasificar : {E : Type} → Politica E → Encontrado E → Hallazgo
  /-- Juntar los informes de varias operaciones. -/
  juntar : List Informe → Conjunto
  /-- Decir si unos hallazgos frenan (un merge, un test, una salida distinta de cero). Qué
      código de salida se usa es de cada cara. -/
  frena : List Hallazgo → Bool
  /-- Atender un reparable: intentar el arreglo y decir qué pasó. -/
  atender : {S F : Type} → [DecidableEq F] → (S → F) → Reparacion S → Hallazgo → S →
    S × Hallazgo

namespace ModuloHallazgos

/-- El contrato. -/
structure Cumple (m : ModuloHallazgos) : Prop where
  /-- Clasificar no cambia de qué se habla. -/
  conserva : ∀ (E : Type) (pol : Politica E) (e : Encontrado E),
    (m.clasificar pol e).codigo = e.codigo ∧ (m.clasificar pol e).sujeto = e.sujeto ∧
    (m.clasificar pol e).que = e.que ∧ (m.clasificar pol e).origen = e.origen ∧
    (m.clasificar pol e).noMirado = e.noMirado
  /-- El piso: cómo están las cosas afuera nunca es un error, diga lo que diga la política.

      DECISIÓN PENDIENTE (propuesta del coordinador, 2026-11-30). Sale de JP: "que haya un
      archivo modificado o no trackeado NUNCA debería impedir un merge o un test", y del
      principio 3 (`principios/README.md`: "afuera las cosas se mueven, se renombran y
      desaparecen sin pedir permiso, y eso es normal"). -/
  piso : ∀ (E : Type) (pol : Politica E) (e : Encontrado E),
    e.origen = .estadoDeAfuera → (m.clasificar pol e).clase ≠ .error
  /-- Solo es reparable lo que se puede rehacer. Arreglar solo algo declarado u observado
      sería decidir por alguien (principio 7). -/
  solo_rehacible : ∀ (E : Type) (pol : Politica E) (e : Encontrado E),
    (m.clasificar pol e).clase = .reparable → e.rehacible = true
  /-- Fuera de esos dos límites, vale lo que dice la política, con su texto.

      DECISIÓN PENDIENTE: qué clase queda cuando un límite corrige a la política. El spec no
      lo dice. La instancia de referencia deja "esperado" lo que viene de afuera, y "error"
      lo que la política llamó reparable y no se puede rehacer. -/
  sigue_politica : ∀ (E : Type) (pol : Politica E) (e : Encontrado E),
    ¬ (e.origen = .estadoDeAfuera ∧ (pol e.estado).clase = .error) →
    ¬ ((pol e.estado).clase = .reparable ∧ e.rehacible = false) →
    (m.clasificar pol e).detalle = (pol e.estado).detalle
  /-- Juntar no cambia el resultado de ninguna operación: el error de una no detiene a las
      otras. -/
  juntar_resultados : ∀ is, (m.juntar is).resultados = is.map (·.resultado)
  /-- Juntar no pierde ni inventa hallazgos. -/
  juntar_hallazgos : ∀ is h, h ∈ (m.juntar is).hallazgos ↔ ∃ i ∈ is, h ∈ i.hallazgos
  /-- Frena si y solo si hay un error. -/
  frena_fiel : ∀ hs, m.frena hs = true ↔ tieneError hs
  /-- Si el arreglo sirve, queda hecho, y el hallazgo pasa a esperado y dice qué se
      arregló. -/
  atender_repara : ∀ (S F : Type) [DecidableEq F] (fuera : S → F) (r : Reparacion S)
    (h : Hallazgo) (s s' : S) (a : TextoLleno), h.detalle = .reparable a →
    r.sirve fuera s s' →
    (m.atender fuera r h s).1 = s' ∧ (m.atender fuera r h s).2.detalle = .esperado (some r.dice)
  /-- Si no sirve (falló, el problema sigue, o tocó algo que no es caché), no cambia nada y
      el hallazgo pasa a error, con cómo se repara a mano. -/
  atender_falla : ∀ (S F : Type) [DecidableEq F] (fuera : S → F) (r : Reparacion S)
    (h : Hallazgo) (s : S) (a : TextoLleno), h.detalle = .reparable a →
    (¬ ∃ s', r.sirve fuera s s') →
    (m.atender fuera r h s).1 = s ∧ (m.atender fuera r h s).2.detalle = .error a
  /-- Lo que no es reparable no se atiende: queda igual. -/
  atender_solo_reparables : ∀ (S F : Type) [DecidableEq F] (fuera : S → F)
    (r : Reparacion S) (h : Hallazgo) (s : S), (∀ a, h.detalle ≠ .reparable a) →
    m.atender fuera r h s = (s, h)
  /-- Atender no cambia de qué se habla. -/
  atender_conserva : ∀ (S F : Type) [DecidableEq F] (fuera : S → F) (r : Reparacion S)
    (h : Hallazgo) (s : S),
    (m.atender fuera r h s).2.codigo = h.codigo ∧ (m.atender fuera r h s).2.sujeto = h.sujeto ∧
    (m.atender fuera r h s).2.origen = h.origen ∧ (m.atender fuera r h s).2.que = h.que ∧
    (m.atender fuera r h s).2.noMirado = h.noMirado
  /-- Cuando un límite corrige a la política, la clase que queda está fijada: lo que viene de
      afuera queda "esperado", y lo que la política llamó reparable y no se puede rehacer
      queda "error", con el mismo texto.

      DECISIÓN PENDIENTE (fijada así en esta etapa, la confirma JP). Sin esta ley una
      implementación podía contestar "esperado" donde la política decía reparable y no se
      podía rehacer, y esconder algo roto. -/
  con_limites : ∀ (E : Type) (pol : Politica E) (e : Encontrado E),
    (m.clasificar pol e).detalle =
      (pol e.estado).conLimites (decide (e.origen = .estadoDeAfuera)) e.rehacible

/-! ### Lo esperable nunca frena -/

/-- Hallazgos sin ningún error no frenan. Esperados y reparables nunca impiden un merge ni un
    test (`estado-y-git.md`, regla 2). -/
theorem sin_error_no_frena (m : ModuloHallazgos) (c : m.Cumple) (hs : List Hallazgo)
    (h : ∀ x ∈ hs, x.clase ≠ .error) : m.frena hs = false := by
  cases e : m.frena hs with
  | false => rfl
  | true =>
    obtain ⟨x, hx, ex⟩ := (c.frena_fiel hs).mp e
    exact absurd ex (h x hx)

/-- Lo que viene de cómo están las cosas afuera no frena, con cualquier política. Ni la que
    dice que todo es error. -/
theorem afuera_nunca_frena (m : ModuloHallazgos) (c : m.Cumple) {E : Type}
    (pol : Politica E) (es : List (Encontrado E))
    (h : ∀ e ∈ es, e.origen = .estadoDeAfuera) : m.frena (es.map (m.clasificar pol)) = false := by
  apply sin_error_no_frena m c
  intro x hx
  obtain ⟨e, he, rfl⟩ := List.mem_map.mp hx
  exact c.piso E pol e (h e he)

/-- Un error frena aunque esté rodeado de esperados. -/
theorem un_error_frena (m : ModuloHallazgos) (c : m.Cumple) (hs : List Hallazgo) (x : Hallazgo)
    (hx : x ∈ hs) (e : x.clase = .error) : m.frena hs = true :=
  (c.frena_fiel hs).mpr ⟨x, hx, e⟩

/-- Frenar no depende del orden ni de cómo se agrupen los hallazgos. -/
theorem frena_junta (m : ModuloHallazgos) (c : m.Cumple) (a b : List Hallazgo) :
    m.frena (a ++ b) = (m.frena a || m.frena b) := by
  have key : m.frena (a ++ b) = true ↔ (m.frena a || m.frena b) = true := by
    rw [Bool.or_eq_true, c.frena_fiel, c.frena_fiel, c.frena_fiel]
    simp only [tieneError, List.mem_append]
    constructor
    · rintro ⟨x, hx | hx, e⟩
      · exact Or.inl ⟨x, hx, e⟩
      · exact Or.inr ⟨x, hx, e⟩
    · rintro (⟨x, hx, e⟩ | ⟨x, hx, e⟩)
      · exact ⟨x, Or.inl hx, e⟩
      · exact ⟨x, Or.inr hx, e⟩
  cases x : m.frena (a ++ b) <;> cases y : (m.frena a || m.frena b) <;> simp_all

/-- Varias operaciones juntas frenan si y solo si alguna trae un error. Y entonces esa no se
    hizo. Antes decía "si y solo si alguna no se hizo": ya no, porque una operación puede no
    hacerse por algo que no es un error (un choque al editar). -/
theorem frena_sii_alguna_con_error (m : ModuloHallazgos) (c : m.Cumple) (is : List Informe) :
    m.frena (m.juntar is).hallazgos = true ↔ ∃ i ∈ is, tieneError i.hallazgos := by
  rw [c.frena_fiel]
  constructor
  · rintro ⟨h, hh, e⟩
    obtain ⟨i, hi, hin⟩ := (c.juntar_hallazgos is h).mp hh
    exact ⟨i, hi, h, hin, e⟩
  · rintro ⟨i, hi, h, hin, e⟩
    exact ⟨h, (c.juntar_hallazgos is h).mpr ⟨i, hi, hin⟩, e⟩

/-- Si varias operaciones juntas frenan, alguna no se hizo. -/
theorem frena_es_que_alguna_no_se_hizo (m : ModuloHallazgos) (c : m.Cumple) (is : List Informe)
    (b : ∀ i ∈ is, i.Bien) (hf : m.frena (m.juntar is).hallazgos = true) :
    ∃ i ∈ is, i.resultado = .noSeHizo := by
  obtain ⟨i, hi, e⟩ := (frena_sii_alguna_con_error m c is).mp hf
  exact ⟨i, hi, (b i hi).error_detiene e⟩

/-- Los límites: quien contesta "esperado" donde la política decía reparable, lo encontrado
    no se puede rehacer y no viene de afuera, no cumple. Es el caso del concilio. -/
theorem esconder_lo_roto_no_cumple (m : ModuloHallazgos) (E : Type) (pol : Politica E)
    (e : Encontrado E) (a : TextoLleno) (hp : pol e.estado = .reparable a)
    (hr : e.rehacible = false) (ho : e.origen ≠ .estadoDeAfuera)
    (hm : (m.clasificar pol e).clase = .esperado) : ¬ m.Cumple := by
  intro c
  have := c.con_limites E pol e
  have d : decide (e.origen = .estadoDeAfuera) = false := by simp [ho]
  rw [hp, hr, d] at this
  simp [Hallazgo.clase, this, Veredicto.conLimites, Detalle.clase] at hm

/-- Y quien vuelve reparable algo que viene de cómo están las cosas afuera, tampoco. -/
theorem reparar_lo_de_afuera_no_cumple (m : ModuloHallazgos) (E : Type) (pol : Politica E)
    (e : Encontrado E) (c0 : TextoLleno) (hp : pol e.estado = .error c0)
    (ho : e.origen = .estadoDeAfuera) (hm : (m.clasificar pol e).clase ≠ .esperado) :
    ¬ m.Cumple := by
  intro c
  have := c.con_limites E pol e
  have d : decide (e.origen = .estadoDeAfuera) = true := by simp [ho]
  rw [hp, d] at this
  simp [Hallazgo.clase, this, Veredicto.conLimites, Detalle.clase] at hm

/-! ### Exponer una operación: clasificar sus avisos -/

/-- Clasificar un aviso con la política del store. -/
def clasificarAviso (m : ModuloHallazgos) (pol : Politica String) (a : Aviso) : Hallazgo :=
  m.clasificar pol a

/-- Exponer una operación de un módulo: se clasifican sus avisos con la política, y si alguno
    es un error la operación no se hace. Es lo que hace quien expone, no el módulo. -/
def exponer (m : ModuloHallazgos) (pol : Politica String) {S : Type} (f : S → S × Reporte) :
    Informada S := fun s =>
  let hs := (f s).2.avisos.map (m.clasificarAviso pol)
  if m.frena hs = true then (s, ⟨.noSeHizo, hs⟩) else ((f s).1, ⟨(f s).2.resultado, hs⟩)

/-- Una operación que reporta bien y que no cambia nada cuando no se hizo, expuesta con
    cualquier política, es una operación honesta: informa bien y no queda a medias. -/
theorem exponer_honesta (m : ModuloHallazgos) (c : m.Cumple) (pol : Politica String) {S : Type}
    (f : S → S × Reporte) (hb : ∀ s, (f s).2.Bien)
    (hn : ∀ s, (f s).2.resultado ≠ .seHizo → (f s).1 = s) : (m.exponer pol f).Honesta := by
  have texto : ∀ s, ∀ h ∈ (f s).2.avisos.map (m.clasificarAviso pol), h.que ≠ "" := by
    intro s h hh
    obtain ⟨a, ha, rfl⟩ := List.mem_map.mp hh
    simp only [clasificarAviso]
    rw [(c.conserva String pol a).2.2.1]
    exact (hb s).con_texto a ha
  constructor
  · intro s
    simp only [exponer]
    split
    · rename_i hf
      obtain ⟨h, hh, _⟩ := (c.frena_fiel _).mp hf
      exact ⟨fun _ => ⟨h, hh, texto s h hh⟩, fun _ => rfl⟩
    · rename_i hf
      constructor
      · intro hr
        simp only at hr
        cases hl : (f s).2.avisos with
        | nil => exact absurd hl ((hb s).no_callado hr)
        | cons a as =>
          exact ⟨m.clasificarAviso pol a, by simp,
            texto s _ (by simp [hl])⟩
      · intro he
        exact absurd ((c.frena_fiel _).mpr he) hf
  · intro s hr
    simp only [exponer] at hr ⊢
    split
    · rfl
    · rename_i hf
      simp only [hf] at hr
      exact hn s hr

/-- Una operación que se hizo sigue hecha después de juntarla con una que falló. -/
theorem la_falla_de_otra_no_cambia_el_resultado (m : ModuloHallazgos) (c : m.Cumple)
    (antes despues : List Informe) (i : Informe) :
    (m.juntar (antes ++ i :: despues)).resultados[antes.length]? = some i.resultado := by
  rw [c.juntar_resultados]
  simp

/-! ### Reparar -/

/-- Atender nunca cambia lo que no es caché, sea cual sea el arreglo que le pasen
    (`estado-y-git.md`: lo reparable es caché; `criterios.md`, principio 8: una consulta no
    arregla por su cuenta lo que encontró). -/
theorem atender_no_toca_lo_firme (m : ModuloHallazgos) (c : m.Cumple) {S F : Type}
    [DecidableEq F] (fuera : S → F) (r : Reparacion S) (h : Hallazgo) (s : S) :
    fuera (m.atender fuera r h s).1 = fuera s := by
  cases hd : h.detalle with
  | reparable a =>
    by_cases ex : ∃ s', r.sirve fuera s s'
    · obtain ⟨s', hs⟩ := ex
      rw [(c.atender_repara S F fuera r h s s' a hd hs).1]
      exact hs.2.2
    · rw [(c.atender_falla S F fuera r h s a hd ex).1]
  | esperado x =>
    rw [c.atender_solo_reparables S F fuera r h s (by intro a e; rw [hd] at e; cases e)]
  | error x =>
    rw [c.atender_solo_reparables S F fuera r h s (by intro a e; rw [hd] at e; cases e)]

/-- Se arregla una vez: si atender un reparable no termina en error, la misma comprobación ya
    no encuentra el problema (`estado-y-git.md`, regla 3: "sin volverse un problema
    recurrente"). -/
theorem atendido_no_vuelve (m : ModuloHallazgos) (c : m.Cumple) {S F : Type} [DecidableEq F]
    (fuera : S → F) (r : Reparacion S) (h : Hallazgo) (s : S) (a : TextoLleno)
    (hd : h.detalle = .reparable a) (ne : (m.atender fuera r h s).2.clase ≠ .error) :
    r.detecta (m.atender fuera r h s).1 = false := by
  by_cases ex : ∃ s', r.sirve fuera s s'
  · obtain ⟨s', hs⟩ := ex
    rw [(c.atender_repara S F fuera r h s s' a hd hs).1]
    exact hs.2.1
  · have e := (c.atender_falla S F fuera r h s a hd ex).2
    exact absurd (by rw [Hallazgo.clase, e]; rfl) ne

/-- Atender un reparable nunca lo deja como reparable: o queda arreglado y dicho, o es un
    error que dice cómo se repara a mano. -/
theorem atendido_queda_resuelto (m : ModuloHallazgos) (c : m.Cumple) {S F : Type}
    [DecidableEq F] (fuera : S → F) (r : Reparacion S) (h : Hallazgo) (s : S) (a : TextoLleno)
    (hd : h.detalle = .reparable a) :
    (m.atender fuera r h s).2.detalle = .esperado (some r.dice) ∨
    ((m.atender fuera r h s).2.detalle = .error a ∧ (m.atender fuera r h s).1 = s) := by
  by_cases ex : ∃ s', r.sirve fuera s s'
  · obtain ⟨s', hs⟩ := ex
    exact Or.inl (c.atender_repara S F fuera r h s s' a hd hs).2
  · have e := c.atender_falla S F fuera r h s a hd ex
    exact Or.inr ⟨e.2, e.1⟩

/-! ### El contrato se puede cumplir -/

/-- La instancia de referencia. -/
def referencia : ModuloHallazgos :=
  { clasificar := fun pol e =>
      { codigo := e.codigo, sujeto := e.sujeto, que := e.que, origen := e.origen
        noMirado := e.noMirado
        detalle := (pol e.estado).conLimites (decide (e.origen = .estadoDeAfuera))
          e.rehacible }
    juntar := fun is =>
      { resultados := is.map (·.resultado), hallazgos := is.flatMap (·.hallazgos) }
    frena := fun hs => hs.any (fun h => decide (h.clase = .error))
    atender := fun fuera r h s =>
      match h.detalle with
      | .reparable a =>
        match r.arregla s with
        | some s' =>
          if r.detecta s' = false ∧ fuera s' = fuera s then
            (s', { h with detalle := .esperado (some r.dice) })
          else (s, { h with detalle := .error a })
        | none => (s, { h with detalle := .error a })
      | _ => (s, h) }

theorem referencia_cumple : referencia.Cumple := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro E pol e; exact ⟨rfl, rfl, rfl, rfl, rfl⟩
  · intro E pol e ho
    show ((pol e.estado).conLimites (decide (e.origen = .estadoDeAfuera)) e.rehacible).clase
      ≠ .error
    have d : decide (e.origen = .estadoDeAfuera) = true := by simp [ho]
    rw [d]
    cases pol e.estado <;> cases e.rehacible <;> simp [Veredicto.conLimites, Detalle.clase]
  · intro E pol e
    show ((pol e.estado).conLimites (decide (e.origen = .estadoDeAfuera)) e.rehacible).clase
      = .reparable → _
    generalize decide (e.origen = .estadoDeAfuera) = b
    cases pol e.estado <;> cases e.rehacible <;> cases b <;>
      simp [Veredicto.conLimites, Detalle.clase]
  · intro E pol e n1 n2
    show (pol e.estado).conLimites (decide (e.origen = .estadoDeAfuera)) e.rehacible
      = (pol e.estado).detalle
    cases hp : pol e.estado with
    | esperado => rfl
    | error c =>
      have : e.origen ≠ .estadoDeAfuera := fun x => n1 ⟨x, by rw [hp]; rfl⟩
      have d : decide (e.origen = .estadoDeAfuera) = false := by simp [this]
      rw [d]; rfl
    | reparable a =>
      have : e.rehacible = true := by
        cases x : e.rehacible with
        | true => rfl
        | false => exact absurd ⟨by rw [hp]; rfl, x⟩ n2
      rw [this]
      cases decide (e.origen = .estadoDeAfuera) <;> rfl
  · intro is; rfl
  · intro is h; simp [referencia, List.mem_flatMap]
  · intro hs; simp [referencia, tieneError, List.any_eq_true]
  · intro S F _ fuera r h s s' a hd hs
    obtain ⟨h1, h2, h3⟩ := hs
    simp [referencia, hd, h1, h2, h3]
  · intro S F _ fuera r h s a hd ex
    simp only [referencia, hd]
    cases ha : r.arregla s with
    | none => exact ⟨rfl, rfl⟩
    | some s' =>
      have : ¬ (r.detecta s' = false ∧ fuera s' = fuera s) :=
        fun x => ex ⟨s', ha, x.1, x.2⟩
      simp [this]
  · intro S F _ fuera r h s na
    cases hd : h.detalle with
    | reparable a => exact absurd hd (na a)
    | esperado x => simp [referencia, hd]
    | error x => simp [referencia, hd]
  · intro S F _ fuera r h s
    simp only [referencia]
    cases hd : h.detalle with
    | reparable a =>
      cases r.arregla s with
      | none => exact ⟨rfl, rfl, rfl, rfl, rfl⟩
      | some s' => simp only; split <;> exact ⟨rfl, rfl, rfl, rfl, rfl⟩
    | esperado x => exact ⟨rfl, rfl, rfl, rfl, rfl⟩
    | error x => exact ⟨rfl, rfl, rfl, rfl, rfl⟩
  · intro E pol e; rfl

/-! ### Implementaciones tramposas que no cumplen -/

private def unTexto : TextoLleno := ⟨"x", by decide⟩

private def unEncontrado (o : Origen) : Encontrado Unit :=
  { estado := (), origen := o, rehacible := false, codigo := "c", sujeto := "s", que := "q"
    noMirado := none }

/-- No mira la política: para él todo es esperado. Nunca frena nada. -/
def manso : ModuloHallazgos :=
  { referencia with
    clasificar := fun _ e =>
      { codigo := e.codigo, sujeto := e.sujeto, que := e.que, origen := e.origen
        noMirado := e.noMirado, detalle := .esperado none } }

theorem manso_no_cumple : ¬ manso.Cumple := by
  intro c
  have a := c.sigue_politica Unit (fun _ => .error unTexto) (unEncontrado .adentro)
    (by simp [unEncontrado]) (by simp [Veredicto.clase, Veredicto.detalle, Detalle.clase])
  simp [manso, Veredicto.detalle] at a

/-- Obedece a la política en todo, también cuando llama error a un archivo modificado. -/
def obediente : ModuloHallazgos :=
  { referencia with
    clasificar := fun pol e =>
      { codigo := e.codigo, sujeto := e.sujeto, que := e.que, origen := e.origen
        noMirado := e.noMirado, detalle := (pol e.estado).detalle } }

theorem obediente_no_cumple : ¬ obediente.Cumple := by
  intro c
  have a := c.piso Unit (fun _ => .error unTexto) (unEncontrado .estadoDeAfuera) rfl
  simp [obediente, Hallazgo.clase, Veredicto.detalle, Detalle.clase] at a

/-- Nunca frena, haya o no errores. -/
def queNuncaFrena : ModuloHallazgos :=
  { referencia with frena := fun _ => false }

theorem queNuncaFrena_no_cumple : ¬ queNuncaFrena.Cumple := by
  intro c
  have a := un_error_frena _ c
    [⟨"c", "s", "q", .adentro, .error unTexto, none⟩] _ (List.mem_singleton.mpr rfl) rfl
  simp [queNuncaFrena] at a

/-- Dice que arregló y no hace nada. -/
def queArreglaDeMentira : ModuloHallazgos :=
  { referencia with
    atender := fun _ r h s => (s, { h with detalle := .esperado (some r.dice) }) }

theorem queArreglaDeMentira_no_cumple : ¬ queArreglaDeMentira.Cumple := by
  intro c
  -- El estado es un número; el problema es que sea 0; el arreglo lo deja en 1.
  let r : Reparacion Nat :=
    { detecta := fun n => n == 0, arregla := fun _ => some 1, dice := unTexto }
  have a := atendido_no_vuelve _ c (fun _ : Nat => ()) r
    ⟨"c", "s", "q", .adentro, .reparable unTexto, none⟩ 0 unTexto rfl
    (by simp [queArreglaDeMentira, Hallazgo.clase, Detalle.clase])
  simp [queArreglaDeMentira, r] at a

/-- Pierde hallazgos al juntar: se queda con los del primer informe. -/
def queTapa : ModuloHallazgos :=
  { referencia with
    juntar := fun is =>
      { resultados := is.map (·.resultado), hallazgos := (is.head?.map (·.hallazgos)).getD [] } }

theorem queTapa_no_cumple : ¬ queTapa.Cumple := by
  intro c
  let e : Hallazgo := ⟨"c", "s", "q", .adentro, .error unTexto, none⟩
  have a := (c.juntar_hallazgos [⟨.seHizo, []⟩, ⟨.noSeHizo, [e]⟩] e).mpr
    ⟨⟨.noSeHizo, [e]⟩, by simp, List.mem_singleton.mpr rfl⟩
  simp [queTapa] at a

end ModuloHallazgos

/-! ## El informe de una lectura (principio 8) -/

/-- Una respuesta con sus hallazgos. Es una mirada ya clasificada. -/
structure InformeDeLectura (α : Type) where
  respuesta : Respuesta α
  hallazgos : List Hallazgo

/-- Un informe de lectura bien hecho. -/
structure InformeDeLectura.Bien {α : Type} (i : InformeDeLectura α) : Prop where
  /-- Todo lo que el alcance dice que faltó tiene un hallazgo que lo explica. -/
  explicado : ∀ x ∈ i.respuesta.alcance.faltantes, ∃ h ∈ i.hallazgos, h.noMirado = some x
  /-- Si un hallazgo dejó algo sin mirar, la respuesta no puede decir que miró todo. -/
  limitado : (∃ h ∈ i.hallazgos, h.noMirado.isSome = true) → i.respuesta.alcance ≠ .todo

/-- Al juntar dos alcances no se pierde nada de lo que faltó en cada uno. -/
theorem faltantes_junta (x y : Alcance) (s : String) :
    s ∈ (x.junta y).faltantes ↔ s ∈ x.faltantes ∨ s ∈ y.faltantes := by
  cases x <;> cases y <;> simp [Alcance.junta, Alcance.faltantes]

/-- Juntar dos lecturas bien informadas da una lectura bien informada: el alcance es la
    junta de los dos y los hallazgos son los de las dos. Vale para cualquier forma de
    combinar lo hallado. -/
theorem junta_bien {α : Type} (a b : InformeDeLectura α) (ha : a.Bien) (hb : b.Bien)
    (hallado : List α) :
    InformeDeLectura.Bien
      { respuesta := ⟨hallado, a.respuesta.alcance.junta b.respuesta.alcance⟩
        hallazgos := a.hallazgos ++ b.hallazgos } := by
  constructor
  · intro x hx
    rcases (faltantes_junta _ _ x).mp hx with h | h
    · obtain ⟨g, hg, e⟩ := ha.explicado x h
      exact ⟨g, List.mem_append.mpr (Or.inl hg), e⟩
    · obtain ⟨g, hg, e⟩ := hb.explicado x h
      exact ⟨g, List.mem_append.mpr (Or.inr hg), e⟩
  · rintro ⟨g, hg, e⟩ t
    have ⟨ta, tb⟩ := (junta_todo _ _).mp t
    rcases List.mem_append.mp hg with h | h
    · exact ha.limitado ⟨g, h, e⟩ ta
    · exact hb.limitado ⟨g, h, e⟩ tb

/-- Una lectura bien informada, vacía, y sin ningún hallazgo que deje algo sin mirar, no
    dice que faltó algo: el vacío es "no hay", no "no se miró". -/
theorem sin_limites_no_falta_nada {α : Type} (i : InformeDeLectura α) (b : i.Bien)
    (n : ∀ h ∈ i.hallazgos, h.noMirado = none) : i.respuesta.alcance.faltantes = [] := by
  cases e : i.respuesta.alcance.faltantes with
  | nil => rfl
  | cons x xs =>
    obtain ⟨h, hh, eh⟩ := b.explicado x (by rw [e]; simp)
    rw [n h hh] at eh; cases eh

/-- Una lectura tramposa: un hallazgo dejó algo sin mirar y la respuesta dice que miró
    todo. -/
def lecturaQueEsconde : InformeDeLectura Nat :=
  { respuesta := ⟨[], .todo⟩
    hallazgos := [⟨"c", "store enlazado", "no está", .estadoDeAfuera, .esperado none,
      some "store enlazado"⟩] }

theorem lecturaQueEsconde_no_esta_bien : ¬ lecturaQueEsconde.Bien := by
  intro b
  exact b.limitado ⟨_, List.mem_singleton.mpr rfl, rfl⟩ rfl

end SldbSpec
