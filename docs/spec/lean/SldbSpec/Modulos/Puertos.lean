/-
  Contrato del módulo Puertos.

  `docs/spec/mecanismos/modulos.md`: "Es el único lugar que habla con lo que no es sldb.
  Entrega: una interfaz por cada cosa de afuera. Depende de: nada. Habla afuera con: git, el
  motor de base de datos, tree-sitter, el disco. No decide nada. No conoce nodos ni árboles."

  Son seis puertos: disco, git, motor, sintaxis (tree-sitter), reloj e identidades. Los dos
  últimos salen de `docs/spec/modulos/grafo.md` ("guardar y leer, la identidad nueva, el
  reloj").

  El contrato es de refinamiento, como el de Grafo, pero contra un modelo del afuera. Cada
  puerto trabaja sobre un mundo `W` (lo que de verdad hay afuera) y dice cómo se lee ese mundo
  como modelo (`ver`). Cumple si lo que contesta es lo que el modelo dice que hay. Así un
  puerto que no lee, que contesta siempre lo mismo o que no escribe no cumple.

  "No decide nada" se fija de tres formas:
  - este archivo solo toma el vocabulario base (`Lectura`, `Escritura`, de
    `Modulos/Hallazgos.lean`): el contrato no puede nombrar nodos, hechos ni relaciones;
  - cada respuesta queda determinada por lo que hay afuera: el puerto no elige;
  - un puerto contesta "hay esto", "no hay" o "no pude", y no dice si eso es grave.
    Clasificarlo es de quien llama, con el módulo de hallazgos.

  "Leer no cambia nada" aquí es por tipo: una lectura no devuelve un mundo nuevo. Eso no
  prueba nada sobre un puerto real. Para una implementación se comprueba comparando el afuera
  antes y después.

  `todo_afuera` pide que todo afuera posible se pueda ver. Sin eso, un puerto cumpliría
  diciendo que afuera nunca hay nada. Es también lo que usa un test: prepara un afuera y
  compara.
-/
import SldbSpec.Modulos.Hallazgos

namespace SldbSpec

/-! ## Lo común a todos los puertos -/

/-! `Lectura` (hay, no hay, no pude con su motivo) y `Escritura` (listo, no pude) son del
vocabulario base: están en `Modulos/Hallazgos.lean`, y todo el kernel usa esas. -/

abbrev Ruta := String
abbrev Commit := String

/-- En una lista de pares, una clave está entre las claves si y solo si buscarla da algo. -/
theorem clave_en_lista {β : Type} (l : List (String × β)) (k : String) :
    k ∈ l.map Prod.fst ↔ (l.lookup k).isSome = true := by
  induction l with
  | nil => simp
  | cons p l ih =>
    obtain ⟨a, b⟩ := p
    simp only [List.map_cons, List.mem_cons, List.lookup_cons]
    by_cases h : k = a
    · subst h; simp
    · have : (k == a) = false := by simpa using h
      simp [this, h, ih]

/-! ## Disco -/

/-- El modelo del disco: qué hay en cada ruta, y en cuáles no se puede escribir y por qué. -/
structure Disco where
  contenido : Ruta → Lectura String
  negado : Ruta → Option String

/-- El disco con una ruta cambiada. Las demás quedan igual. -/
def Disco.poner (d : Disco) (r : Ruta) (c : String) : Disco :=
  { d with contenido := fun r' => if r' = r then .hay c else d.contenido r' }

/-- Escribir en el modelo. Si la ruta está negada, no se escribe.

    DECISIÓN PENDIENTE: que una escritura que falla deje el disco igual (todo o nada). No sale
    de una frase del spec. kimun escribe así (archivo temporal y renombrar). -/
def Disco.escribir (d : Disco) (r : Ruta) (c : String) : Disco × Escritura :=
  match d.negado r with
  | some m => (d, .noPude m)
  | none => (d.poner r c, .listo)

/-- El puerto del disco sobre un mundo `W`. -/
structure PuertoDisco (W : Type) where
  ver : W → Disco
  leer : W → Ruta → Lectura String
  escribir : W → Ruta → String → W × Escritura

namespace PuertoDisco

variable {W : Type}

/-- El contrato del disco. -/
structure Cumple (p : PuertoDisco W) : Prop where
  /-- Todo disco posible se puede ver. -/
  todo_afuera : ∀ d : Disco, ∃ w, p.ver w = d
  /-- Leer contesta lo que hay: "qué dice hoy un archivo lo dice el archivo" (principio 3). -/
  lee_lo_que_hay : ∀ w r, p.leer w r = (p.ver w).contenido r
  /-- Escribir hace lo que el modelo, y contesta lo que el modelo. -/
  escribe_fiel : ∀ w r c,
    (p.ver (p.escribir w r c).1, (p.escribir w r c).2) = (p.ver w).escribir r c

/-- Escribir solo contesta "no pude" cuando afuera no se puede. El puerto no falla porque
    quiere. -/
theorem falla_solo_si_afuera_niega (p : PuertoDisco W) (h : p.Cumple) (w : W) (r : Ruta)
    (c m : String) : (p.escribir w r c).2 = .noPude m ↔ (p.ver w).negado r = some m := by
  have e := h.escribe_fiel w r c
  simp only [Disco.escribir] at e
  split at e
  · rename_i m' hm
    have e2 := congrArg Prod.snd e
    simp only at e2
    rw [e2, hm]; simp
  · rename_i hm
    have e2 := congrArg Prod.snd e
    simp only at e2
    rw [e2, hm]; simp

/-- Lo que se escribió se lee. -/
theorem leer_tras_escribir (p : PuertoDisco W) (h : p.Cumple) (w : W) (r : Ruta) (c : String)
    (ok : (p.escribir w r c).2 = .listo) : p.leer (p.escribir w r c).1 r = .hay c := by
  have e := h.escribe_fiel w r c
  simp only [Disco.escribir] at e
  split at e
  · have e2 := congrArg Prod.snd e
    simp only at e2
    rw [ok] at e2; cases e2
  · have e1 := congrArg Prod.fst e
    simp only at e1
    rw [h.lee_lo_que_hay, e1]; simp [Disco.poner]

/-- Escribir una ruta no cambia lo que se lee en otra. -/
theorem escribir_no_toca_otra (p : PuertoDisco W) (h : p.Cumple) (w : W) (r r' : Ruta)
    (c : String) (dist : r' ≠ r) : p.leer (p.escribir w r c).1 r' = p.leer w r' := by
  have e := h.escribe_fiel w r c
  simp only [Disco.escribir] at e
  split at e <;>
  · have e1 := congrArg Prod.fst e
    simp only at e1
    rw [h.lee_lo_que_hay, h.lee_lo_que_hay, e1]
    try simp [Disco.poner, dist]

/-- Una escritura que falla no cambia nada de lo que se lee. -/
theorem escritura_fallida_no_cambia (p : PuertoDisco W) (h : p.Cumple) (w : W) (r r' : Ruta)
    (c m : String) (f : (p.escribir w r c).2 = .noPude m) :
    p.leer (p.escribir w r c).1 r' = p.leer w r' := by
  have e := h.escribe_fiel w r c
  simp only [Disco.escribir] at e
  split at e
  · have e1 := congrArg Prod.fst e
    simp only at e1
    rw [h.lee_lo_que_hay, h.lee_lo_que_hay, e1]
  · have e2 := congrArg Prod.snd e
    simp only at e2
    rw [f] at e2; cases e2

/-- Ningún puerto que cumple contesta siempre lo mismo al leer. -/
theorem leer_no_es_constante (p : PuertoDisco W) (h : p.Cumple) :
    ¬ ∃ k, ∀ w r, p.leer w r = k := by
  intro ⟨k, hk⟩
  obtain ⟨w1, e1⟩ := h.todo_afuera ⟨fun _ => .noHay, fun _ => none⟩
  obtain ⟨w2, e2⟩ := h.todo_afuera ⟨fun _ => .hay "", fun _ => none⟩
  have a := h.lee_lo_que_hay w1 ""
  have b := h.lee_lo_que_hay w2 ""
  rw [hk, e1] at a
  rw [hk, e2] at b
  rw [a] at b
  cases b

/-- El modelo, visto como puerto de sí mismo. -/
def referencia : PuertoDisco Disco :=
  { ver := id
    leer := fun d r => d.contenido r
    escribir := fun d r c => d.escribir r c }

theorem referencia_cumple : referencia.Cumple :=
  { todo_afuera := fun d => ⟨d, rfl⟩
    lee_lo_que_hay := fun _ _ => rfl
    escribe_fiel := fun _ _ _ => rfl }

/-- Un puerto tramposo: no mira el disco y dice que no hay nada. -/
def sordo : PuertoDisco Disco :=
  { referencia with leer := fun _ _ => .noHay }

theorem sordo_no_cumple : ¬ sordo.Cumple := by
  intro h
  have a := h.lee_lo_que_hay ⟨fun _ => .hay "x", fun _ => none⟩ "a"
  simp [sordo, referencia] at a

/-- Otro: dice "listo" y no escribe. -/
def queNoEscribe : PuertoDisco Disco :=
  { referencia with escribir := fun d _ _ => (d, .listo) }

theorem queNoEscribe_no_cumple : ¬ queNoEscribe.Cumple := by
  intro h
  have a := leer_tras_escribir _ h ⟨fun _ => .noHay, fun _ => none⟩ "a" "x" rfl
  simp [queNoEscribe, referencia] at a

/-- Otro: no escribe nunca y dice "no pude", aunque afuera se podía. -/
def queSeNiega : PuertoDisco Disco :=
  { referencia with escribir := fun d _ _ => (d, .noPude "no quiero") }

theorem queSeNiega_no_cumple : ¬ queSeNiega.Cumple := by
  intro h
  have a := (falla_solo_si_afuera_niega _ h ⟨fun _ => .noHay, fun _ => none⟩ "a" "x"
    "no quiero").mp rfl
  simp [queSeNiega, referencia] at a

end PuertoDisco

/-! ## Motor de base de datos -/

/-- El modelo del motor: pares de clave y valor, y si el motor no responde y por qué. El par
    más nuevo de una clave va adelante y es el que vale. -/
structure Base where
  caido : Option String
  datos : List (String × String)

/-- El valor guardado bajo una clave. -/
def Base.buscar (b : Base) (k : String) : Option String := b.datos.lookup k

/-- El puerto del motor. Es lo mínimo: guardar, leer y listar. -/
structure PuertoMotor (W : Type) where
  ver : W → Base
  leer : W → String → Lectura String
  guardar : W → String → String → W × Escritura
  listar : W → Lectura (List String)

namespace PuertoMotor

variable {W : Type}

/-- El contrato del motor. -/
structure Cumple (p : PuertoMotor W) : Prop where
  todo_afuera : ∀ b : Base, ∃ w, p.ver w = b
  /-- Si el motor no responde, toda lectura contesta "no pude" con ese motivo. -/
  leer_caido : ∀ w k m, (p.ver w).caido = some m → p.leer w k = .noPude m
  /-- Leer contesta lo guardado, o que no hay. -/
  leer_fiel : ∀ w k, (p.ver w).caido = none →
    p.leer w k = (match (p.ver w).buscar k with | some v => .hay v | none => .noHay)
  /-- Si el motor no responde, guardar contesta "no pude" y no cambia nada.

      DECISIÓN PENDIENTE: que no cambie nada (todo o nada), igual que en el disco. -/
  guardar_caido : ∀ w k v m, (p.ver w).caido = some m →
    (p.guardar w k v).2 = .noPude m ∧ p.ver (p.guardar w k v).1 = p.ver w
  /-- Si responde, guardar deja el valor bajo su clave y no toca las demás. -/
  guardar_fiel : ∀ w k v, (p.ver w).caido = none →
    (p.guardar w k v).2 = .listo ∧ (p.ver (p.guardar w k v).1).caido = none ∧
    ∀ k', (p.ver (p.guardar w k v).1).buscar k' =
      if k' = k then some v else (p.ver w).buscar k'
  listar_caido : ∀ w m, (p.ver w).caido = some m → p.listar w = .noPude m
  /-- Listar entrega justo las claves que tienen valor. El orden no se fija. -/
  listar_fiel : ∀ w, (p.ver w).caido = none →
    ∃ l, p.listar w = .hay l ∧ ∀ k, k ∈ l ↔ ((p.ver w).buscar k).isSome = true

/-- Lo guardado se lee. -/
theorem leer_tras_guardar (p : PuertoMotor W) (h : p.Cumple) (w : W) (k v : String)
    (ok : (p.ver w).caido = none) : p.leer (p.guardar w k v).1 k = .hay v := by
  have ⟨_, c, b⟩ := h.guardar_fiel w k v ok
  rw [h.leer_fiel _ _ c, b k]; simp

/-- Guardar una clave no cambia lo que se lee en otra. -/
theorem guardar_no_toca_otra (p : PuertoMotor W) (h : p.Cumple) (w : W) (k k' v : String)
    (dist : k' ≠ k) : p.leer (p.guardar w k v).1 k' = p.leer w k' := by
  cases ok : (p.ver w).caido with
  | some m =>
    have ⟨_, e⟩ := h.guardar_caido w k v m ok
    rw [h.leer_caido _ _ m (by rw [e]; exact ok), h.leer_caido _ _ m ok]
  | none =>
    have ⟨_, c, b⟩ := h.guardar_fiel w k v ok
    rw [h.leer_fiel _ _ c, h.leer_fiel _ _ ok, b k']; simp [dist]

/-- Vale lo último que se guardó bajo una clave. -/
theorem vale_lo_ultimo (p : PuertoMotor W) (h : p.Cumple) (w : W) (k v v' : String)
    (ok : (p.ver w).caido = none) :
    p.leer (p.guardar (p.guardar w k v).1 k v').1 k = .hay v' :=
  leer_tras_guardar p h _ k v' (h.guardar_fiel w k v ok).2.1

/-- Una clave recién guardada sale al listar. -/
theorem listar_tras_guardar (p : PuertoMotor W) (h : p.Cumple) (w : W) (k v : String)
    (ok : (p.ver w).caido = none) :
    ∃ l, p.listar (p.guardar w k v).1 = .hay l ∧ k ∈ l := by
  have ⟨_, c, b⟩ := h.guardar_fiel w k v ok
  obtain ⟨l, e, m⟩ := h.listar_fiel _ c
  exact ⟨l, e, (m k).mpr (by rw [b k]; simp)⟩

/-- Listar y leer no se contradicen: una clave sale al listar si y solo si leerla da algo. -/
theorem listar_y_leer (p : PuertoMotor W) (h : p.Cumple) (w : W) (l : List String)
    (e : p.listar w = .hay l) (k : String) : k ∈ l ↔ ∃ v, p.leer w k = .hay v := by
  cases ok : (p.ver w).caido with
  | some m => rw [h.listar_caido w m ok] at e; cases e
  | none =>
    obtain ⟨l', e', m⟩ := h.listar_fiel w ok
    rw [e] at e'; cases e'
    rw [m k, h.leer_fiel w k ok]
    cases (p.ver w).buscar k <;> simp

/-- Un puerto que cumple no puede declararse siempre caído: hay un mundo donde guardar
    funciona y lo guardado se lee. -/
theorem no_siempre_caido (p : PuertoMotor W) (h : p.Cumple) (k v : String) :
    ∃ w, (p.guardar w k v).2 = .listo ∧ p.leer (p.guardar w k v).1 k = .hay v := by
  obtain ⟨w, e⟩ := h.todo_afuera ⟨none, []⟩
  have ok : (p.ver w).caido = none := by rw [e]
  exact ⟨w, (h.guardar_fiel w k v ok).1, leer_tras_guardar p h w k v ok⟩

/-- El modelo, visto como puerto de sí mismo. -/
def referencia : PuertoMotor Base :=
  { ver := id
    leer := fun b k =>
      match b.caido with
      | some m => .noPude m
      | none => match b.buscar k with
        | some v => .hay v
        | none => .noHay
    guardar := fun b k v =>
      match b.caido with
      | some m => (b, .noPude m)
      | none => ({ b with datos := (k, v) :: b.datos }, .listo)
    listar := fun b =>
      match b.caido with
      | some m => .noPude m
      | none => .hay (b.datos.map Prod.fst) }

theorem referencia_cumple : referencia.Cumple := by
  refine ⟨fun b => ⟨b, rfl⟩, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro w k m e
    have e' : w.caido = some m := e
    simp [referencia, e']
  · intro w k e
    have e' : w.caido = none := e
    simp [referencia, e']
  · intro w k v m e
    have e' : w.caido = some m := e
    simp [referencia, e']
  · intro w k v e
    have e' : w.caido = none := e
    simp only [referencia, e', id]
    refine ⟨trivial, trivial, ?_⟩
    intro k'
    simp only [Base.buscar, List.lookup_cons]
    by_cases d : k' = k
    · simp [d]
    · have : (k' == k) = false := by simpa using d
      simp [this, d]
  · intro w m e
    have e' : w.caido = some m := e
    simp [referencia, e']
  · intro w e
    have e' : w.caido = none := e
    refine ⟨w.datos.map Prod.fst, by simp [referencia, e'], ?_⟩
    intro k
    exact clave_en_lista w.datos k

/-- Un puerto tramposo: dice "listo" y no guarda. -/
def queOlvida : PuertoMotor Base :=
  { referencia with guardar := fun b _ _ => (b, .listo) }

theorem queOlvida_no_cumple : ¬ queOlvida.Cumple := by
  intro h
  have a := leer_tras_guardar _ h ⟨none, []⟩ "k" "v" rfl
  simp [queOlvida, referencia, Base.buscar] at a

/-- Otro: lista siempre vacío. -/
def queNoLista : PuertoMotor Base :=
  { referencia with listar := fun _ => .hay [] }

theorem queNoLista_no_cumple : ¬ queNoLista.Cumple := by
  intro h
  have a := (listar_y_leer _ h ⟨none, [("k", "v")]⟩ [] rfl "k").mpr
    ⟨"v", by simp [queNoLista, referencia, Base.buscar]⟩
  cases a

end PuertoMotor

/-! ## Git -/

/-- En qué estado está un archivo para git. Es información, no un freno
    (`docs/spec/mecanismos/estado-y-git.md`, regla 2). -/
inductive EstadoArchivo where
  | limpio
  | modificado
  | sinVersionar
  | ignorado
  deriving DecidableEq, Repr

/-- El modelo de un repositorio, para lo que sldb le pregunta. `negado` dice por qué no se le
    puede preguntar (no hay repositorio, no hay git). -/
structure Repo where
  negado : Option String
  cabeza : Option Commit
  /-- Los archivos de cada commit conocido, con su contenido. -/
  arbol : Commit → Option (List (Ruta × String))
  estado : Ruta → Option EstadoArchivo

/-- El puerto de git. Solo pregunta: ninguna operación devuelve un mundo nuevo. Escribir en
    git no es del kernel (`modulos.md`: "lo que se hace con git encima de la interfaz" es una
    librería). -/
structure PuertoGit (W : Type) where
  ver : W → Repo
  /-- El commit actual. "No hay" es un repositorio sin commits. -/
  cabeza : W → Lectura Commit
  /-- Qué decía un archivo en un commit. -/
  enCommit : W → Commit → Ruta → Lectura String
  /-- Qué archivos cambiaron entre dos commits. -/
  cambiados : W → Commit → Commit → Lectura (List Ruta)
  /-- En qué estado está un archivo. "No hay" es que git no sabe nada de esa ruta. -/
  estado : W → Ruta → Lectura EstadoArchivo

namespace PuertoGit

variable {W : Type}

/-- El contrato de git. -/
structure Cumple (p : PuertoGit W) : Prop where
  todo_afuera : ∀ r : Repo, ∃ w, p.ver w = r
  /-- Si no se le puede preguntar a git, todo contesta "no pude" con ese motivo. Nunca una
      lista vacía ni un "no hay". -/
  sin_git : ∀ w m, (p.ver w).negado = some m →
    p.cabeza w = .noPude m ∧ (∀ c r, p.enCommit w c r = .noPude m) ∧
    (∀ a b, p.cambiados w a b = .noPude m) ∧ (∀ r, p.estado w r = .noPude m)
  cabeza_fiel : ∀ w, (p.ver w).negado = none →
    p.cabeza w = (match (p.ver w).cabeza with | some c => .hay c | none => .noHay)
  /-- En un commit conocido, un archivo está con su contenido o no está. -/
  enCommit_fiel : ∀ w c t r, (p.ver w).negado = none → (p.ver w).arbol c = some t →
    p.enCommit w c r = (match t.lookup r with | some x => .hay x | none => .noHay)
  /-- Un commit que git no conoce es "no pude", no "no hay". -/
  enCommit_desconocido : ∀ w c r, (p.ver w).negado = none → (p.ver w).arbol c = none →
    ∃ m, p.enCommit w c r = .noPude m
  /-- Cambiaron justo los archivos que no dicen lo mismo en los dos commits. El orden no se
      fija. -/
  cambiados_fiel : ∀ w a b ta tb, (p.ver w).negado = none →
    (p.ver w).arbol a = some ta → (p.ver w).arbol b = some tb →
    ∃ l, p.cambiados w a b = .hay l ∧ ∀ r, r ∈ l ↔ ta.lookup r ≠ tb.lookup r
  cambiados_desconocido : ∀ w a b, (p.ver w).negado = none →
    ((p.ver w).arbol a = none ∨ (p.ver w).arbol b = none) →
    ∃ m, p.cambiados w a b = .noPude m
  estado_fiel : ∀ w r, (p.ver w).negado = none →
    p.estado w r = (match (p.ver w).estado r with | some e => .hay e | none => .noHay)

/-- Entre un commit conocido y él mismo no cambió nada. -/
theorem mismo_commit_sin_cambios (p : PuertoGit W) (h : p.Cumple) (w : W) (a : Commit)
    (t : List (Ruta × String)) (ok : (p.ver w).negado = none)
    (ha : (p.ver w).arbol a = some t) : p.cambiados w a a = .hay [] := by
  obtain ⟨l, e, m⟩ := h.cambiados_fiel w a a t t ok ha ha
  have : l = [] := by
    cases l with
    | nil => rfl
    | cons x xs => exact absurd rfl ((m x).mp (by simp))
  rw [e, this]

/-- Si git contesta qué cambió y un archivo no está en la lista, ese archivo dice lo mismo en
    los dos commits. "Nada cambió" solo se puede contestar habiendo comparado
    (`docs/spec/principios/criterios.md`, principio 8). -/
theorem no_cambiado_dice_lo_mismo (p : PuertoGit W) (h : p.Cumple) (w : W) (a b : Commit)
    (l : List Ruta) (e : p.cambiados w a b = .hay l) (r : Ruta) (nr : r ∉ l) :
    p.enCommit w a r = p.enCommit w b r := by
  cases ok : (p.ver w).negado with
  | some m => rw [(h.sin_git w m ok).2.2.1 a b] at e; cases e
  | none =>
    cases ha : (p.ver w).arbol a with
    | none =>
      obtain ⟨m, e'⟩ := h.cambiados_desconocido w a b ok (Or.inl ha)
      rw [e] at e'; cases e'
    | some ta =>
      cases hb : (p.ver w).arbol b with
      | none =>
        obtain ⟨m, e'⟩ := h.cambiados_desconocido w a b ok (Or.inr hb)
        rw [e] at e'; cases e'
      | some tb =>
        obtain ⟨l', e', m⟩ := h.cambiados_fiel w a b ta tb ok ha hb
        rw [e] at e'; cases e'
        have ig : ta.lookup r = tb.lookup r := by
          have := mt (m r).mpr nr
          simpa using this
        rw [h.enCommit_fiel w a ta r ok ha, h.enCommit_fiel w b tb r ok hb, ig]

/-- Un puerto que cumple no puede contestar siempre "no pude": si afuera hay un repositorio
    con un commit actual, lo dice. -/
theorem no_siempre_sin_git (p : PuertoGit W) (h : p.Cumple) (c : Commit) :
    ∃ w, p.cabeza w = .hay c := by
  obtain ⟨w, e⟩ := h.todo_afuera ⟨none, some c, fun _ => none, fun _ => none⟩
  refine ⟨w, ?_⟩
  rw [h.cabeza_fiel w (by rw [e]), e]

/-- El modelo, visto como puerto de sí mismo. -/
def referencia : PuertoGit Repo :=
  { ver := id
    cabeza := fun g =>
      match g.negado with
      | some m => .noPude m
      | none => match g.cabeza with
        | some c => .hay c
        | none => .noHay
    enCommit := fun g c r =>
      match g.negado with
      | some m => .noPude m
      | none => match g.arbol c with
        | none => .noPude "commit desconocido"
        | some t => match t.lookup r with
          | some x => .hay x
          | none => .noHay
    cambiados := fun g a b =>
      match g.negado with
      | some m => .noPude m
      | none => match g.arbol a, g.arbol b with
        | some ta, some tb =>
          .hay ((ta.map Prod.fst ++ tb.map Prod.fst).filter
            (fun r => decide (ta.lookup r ≠ tb.lookup r)))
        | _, _ => .noPude "commit desconocido"
    estado := fun g r =>
      match g.negado with
      | some m => .noPude m
      | none => match g.estado r with
        | some e => .hay e
        | none => .noHay }

theorem referencia_cumple : referencia.Cumple := by
  refine ⟨fun r => ⟨r, rfl⟩, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro w m e
    have e' : w.negado = some m := e
    simp [referencia, e']
  · intro w e
    have e' : w.negado = none := e
    simp [referencia, e']
  · intro w c t r e ht
    have e' : w.negado = none := e
    have ht' : w.arbol c = some t := ht
    simp [referencia, e', ht']
  · intro w c r e ht
    have e' : w.negado = none := e
    have ht' : w.arbol c = none := ht
    exact ⟨"commit desconocido", by simp [referencia, e', ht']⟩
  · intro w a b ta tb e ha hb
    have e' : w.negado = none := e
    have ha' : w.arbol a = some ta := ha
    have hb' : w.arbol b = some tb := hb
    refine ⟨(ta.map Prod.fst ++ tb.map Prod.fst).filter
      (fun r => decide (ta.lookup r ≠ tb.lookup r)), ?_, ?_⟩
    · show (match w.negado with
        | some m => Lectura.noPude m
        | none => match w.arbol a, w.arbol b with
          | some ta, some tb =>
            Lectura.hay ((ta.map Prod.fst ++ tb.map Prod.fst).filter
              (fun r => decide (ta.lookup r ≠ tb.lookup r)))
          | _, _ => Lectura.noPude "commit desconocido") = _
      rw [e', ha', hb']
    · intro r
      rw [List.mem_filter, List.mem_append, decide_eq_true_eq]
      constructor
      · exact fun x => x.2
      · intro d
        refine ⟨?_, d⟩
        rw [clave_en_lista, clave_en_lista]
        cases x : ta.lookup r with
        | some _ => simp
        | none =>
          cases y : tb.lookup r with
          | some _ => simp
          | none => rw [x, y] at d; exact absurd rfl d
  · intro w a b e hab
    have e' : w.negado = none := e
    refine ⟨"commit desconocido", ?_⟩
    show (match w.negado with
        | some m => Lectura.noPude m
        | none => match w.arbol a, w.arbol b with
          | some ta, some tb =>
            Lectura.hay ((ta.map Prod.fst ++ tb.map Prod.fst).filter
              (fun r => decide (ta.lookup r ≠ tb.lookup r)))
          | _, _ => Lectura.noPude "commit desconocido") = _
    rw [e']
    rcases hab with ha | hb
    · have ha' : w.arbol a = none := ha
      rw [ha']
    · have hb' : w.arbol b = none := hb
      rw [hb']
      cases w.arbol a <;> rfl
  · intro w r e
    have e' : w.negado = none := e
    simp [referencia, e']

/-- Un puerto tramposo: no compara y contesta que nada cambió. -/
def queNoCompara : PuertoGit Repo :=
  { referencia with cambiados := fun _ _ _ => .hay [] }

theorem queNoCompara_no_cumple : ¬ queNoCompara.Cumple := by
  intro h
  let g : Repo :=
    { negado := none, cabeza := none, estado := fun _ => none
      arbol := fun c => if c = "a" then some [("f", "uno")] else some [("f", "dos")] }
  have a := no_cambiado_dice_lo_mismo _ h g "a" "b" [] rfl "f" (by simp)
  simp [queNoCompara, referencia, g] at a

/-- Otro: sin git, contesta "no hay" en vez de "no pude". -/
def queCallaLaFalla : PuertoGit Repo :=
  { referencia with cabeza := fun _ => .noHay }

theorem queCallaLaFalla_no_cumple : ¬ queCallaLaFalla.Cumple := by
  intro h
  have a := (h.sin_git ⟨some "no hay git", none, fun _ => none, fun _ => none⟩
    "no hay git" rfl).1
  simp [queCallaLaFalla, referencia] at a

end PuertoGit

/-! ## Sintaxis (tree-sitter) -/

/-- Una parte de un texto, como la entrega el analizador: su tipo, dónde empieza y termina, y
    cuál parte la contiene (por posición en la lista). Es un dato de afuera: no tiene
    identidad y no es un nodo del grafo ni un árbol del módulo Árboles.

    DECISIÓN PENDIENTE: en qué unidad se cuentan las posiciones (bytes, caracteres,
    grafemas). El spec no lo dice. Aquí es `String.length`. -/
structure Parte where
  tipo : String
  desde : Nat
  hasta : Nat
  padre : Option Nat
  deriving DecidableEq, Repr

/-- La parte cae dentro del texto. -/
def Parte.dentro (p : Parte) (t : String) : Prop := p.desde ≤ p.hasta ∧ p.hasta ≤ t.length

/-- Una gramática instalada: cómo lee un texto. Toda parte que entrega cae dentro del texto. -/
structure Gramatica where
  analizar : String → List Parte
  dentro : ∀ t, ∀ p ∈ analizar t, p.dentro t

/-- El modelo: qué gramática hay para cada lenguaje, si hay. -/
abbrev Gramaticas := String → Option Gramatica

/-- El puerto de sintaxis. -/
structure PuertoSintaxis (W : Type) where
  ver : W → Gramaticas
  /-- Analizar un texto en un lenguaje. -/
  analizar : W → String → String → Lectura (List Parte)

namespace PuertoSintaxis

variable {W : Type}

/-- El contrato de sintaxis. -/
structure Cumple (p : PuertoSintaxis W) : Prop where
  todo_afuera : ∀ g : Gramaticas, ∃ w, p.ver w = g
  /-- Con gramática, entrega lo que la gramática lee. -/
  analiza_fiel : ∀ w l g t, p.ver w l = some g → p.analizar w l t = .hay (g.analizar t)
  /-- Sin gramática para ese lenguaje, es "no pude". -/
  no_soportado : ∀ w l t, p.ver w l = none → ∃ m, p.analizar w l t = .noPude m

/-- Toda parte entregada cae dentro del texto. -/
theorem partes_dentro (p : PuertoSintaxis W) (h : p.Cumple) (w : W) (l t : String)
    (ps : List Parte) (e : p.analizar w l t = .hay ps) : ∀ x ∈ ps, x.dentro t := by
  cases hg : p.ver w l with
  | none => obtain ⟨m, e'⟩ := h.no_soportado w l t hg; rw [e] at e'; cases e'
  | some g =>
    rw [h.analiza_fiel w l g t hg] at e
    cases e
    exact g.dentro t

/-- Un lenguaje no soportado nunca da un árbol, ni vacío. -/
theorem no_soportado_no_da_arbol (p : PuertoSintaxis W) (h : p.Cumple) (w : W) (l t : String)
    (hg : p.ver w l = none) (ps : List Parte) : p.analizar w l t ≠ .hay ps := by
  intro e
  obtain ⟨m, e'⟩ := h.no_soportado w l t hg
  rw [e] at e'; cases e'

/-- El mismo texto con el mismo lenguaje da el mismo árbol: si hay gramática, la respuesta
    depende solo de ella, no de nada más que haya en el mundo. -/
theorem mismo_texto_mismo_arbol (p : PuertoSintaxis W) (h : p.Cumple) (w w' : W)
    (l t : String) (g : Gramatica) (hg : p.ver w l = some g) (hg' : p.ver w' l = some g) :
    p.analizar w l t = p.analizar w' l t := by
  rw [h.analiza_fiel w l g t hg, h.analiza_fiel w' l g t hg']

/-- El modelo, visto como puerto de sí mismo. -/
def referencia : PuertoSintaxis Gramaticas :=
  { ver := id
    analizar := fun gs l t =>
      match gs l with
      | some g => .hay (g.analizar t)
      | none => .noPude ("lenguaje no soportado: " ++ l) }

theorem referencia_cumple : referencia.Cumple := by
  refine ⟨fun g => ⟨g, rfl⟩, ?_, ?_⟩
  · intro w l g t e; simp only [referencia, id] at *; simp [e]
  · intro w l t e
    have e' : w l = none := e
    exact ⟨"lenguaje no soportado: " ++ l, by simp [referencia, e']⟩

/-- Un puerto tramposo: no analiza y entrega un árbol vacío para todo. -/
def queNoAnaliza : PuertoSintaxis Gramaticas :=
  { ver := id, analizar := fun _ _ _ => .hay [] }

theorem queNoAnaliza_no_cumple : ¬ queNoAnaliza.Cumple := by
  intro h
  exact no_soportado_no_da_arbol _ h (fun _ => none) "x" "" rfl [] rfl

end PuertoSintaxis

/-! ## Reloj -/

/-- El puerto del reloj. Pedir la hora cambia el mundo: el instante entregado ya se gastó.
    `piso` es el modelo: un instante por debajo de todos los que se van a entregar.

    El spec no dice cómo se relaciona un instante con la hora de pared. Un reloj de pared
    puede retroceder; este puerto no. -/
structure PuertoReloj (W : Type) where
  piso : W → Nat
  ahora : W → Nat × W

namespace PuertoReloj

variable {W : Type}

/-- El contrato del reloj. -/
structure Cumple (p : PuertoReloj W) : Prop where
  /-- Hay al menos un mundo. Sin esto el contrato se cumplía sobre un mundo vacío, sin
      entregar nunca nada. -/
  hay_mundo : Nonempty W
  /-- El instante entregado es mayor que el piso. -/
  avanza : ∀ w, p.piso w < (p.ahora w).1
  /-- Y el piso sube al menos hasta él: no se vuelve a entregar. -/
  no_vuelve : ∀ w, (p.ahora w).1 ≤ p.piso (p.ahora w).2

/-- Pedir la hora `n` veces seguidas. -/
def instantes (p : PuertoReloj W) (w : W) : Nat → List Nat
  | 0 => []
  | n + 1 => (p.ahora w).1 :: p.instantes (p.ahora w).2 n

theorem instantes_sobre_piso (p : PuertoReloj W) (h : p.Cumple) (n : Nat) :
    ∀ w, ∀ t ∈ p.instantes w n, p.piso w < t := by
  induction n with
  | zero => intro w t ht; cases ht
  | succ n ih =>
    intro w t ht
    simp only [instantes, List.mem_cons] at ht
    rcases ht with rfl | ht
    · exact h.avanza w
    · exact Nat.lt_trans (Nat.lt_of_lt_of_le (h.avanza w) (h.no_vuelve w)) (ih _ t ht)

/-- Los instantes salen en orden estricto: cada uno es mayor que todos los anteriores. Es lo
    que necesita `Grafo.Bien` ("todo hecho y toda ancla son anteriores al reloj"). -/
theorem instantes_crecen (p : PuertoReloj W) (h : p.Cumple) (n : Nat) (w : W) :
    (p.instantes w n).Pairwise (· < ·) := by
  induction n generalizing w with
  | zero => exact List.Pairwise.nil
  | succ n ih =>
    simp only [instantes, List.pairwise_cons]
    exact ⟨fun t ht => Nat.lt_of_le_of_lt (h.no_vuelve w) (instantes_sobre_piso p h n _ t ht),
      ih _⟩

/-- Un contador, como en el modelo del grafo. -/
def referencia : PuertoReloj Nat :=
  { piso := id, ahora := fun n => (n + 1, n + 1) }

theorem referencia_cumple : referencia.Cumple :=
  { hay_mundo := ⟨0⟩, avanza := fun w => Nat.lt_succ_self w, no_vuelve := fun _ => Nat.le_refl _ }

/-- El reloj sobre un mundo vacío no cumple. Es el caso del concilio. -/
theorem mundo_vacio_no_cumple (p : PuertoReloj Empty) : ¬ p.Cumple :=
  fun h => h.hay_mundo.elim (fun w => nomatch w)

/-- Un reloj tramposo: detenido. -/
def detenido : PuertoReloj Nat :=
  { piso := id, ahora := fun n => (n, n) }

theorem detenido_no_cumple : ¬ detenido.Cumple := by
  intro h
  exact absurd (h.avanza 0) (Nat.lt_irrefl 0)

/-- Ningún reloj que cumple entrega dos veces seguidas el mismo instante, sea cual sea su
    `piso`. -/
theorem no_repite (p : PuertoReloj W) (h : p.Cumple) (w : W) :
    (p.ahora w).1 < (p.ahora (p.ahora w).2).1 :=
  Nat.lt_of_le_of_lt (h.no_vuelve w) (h.avanza _)

end PuertoReloj

/-! ## Identidades -/

/-- El puerto de identidades de un store. `I` es la forma de una identidad; el spec no la
    fija. `usadas` es el modelo: las identidades que ya se entregaron en ese store.

    `docs/spec/estructuras.md`, "Nodo": "identidad propia: estable, única dentro de su store,
    nunca reutilizada". Entre stores no promete nada. -/
structure PuertoIdentidades (W I : Type) where
  usadas : W → List I
  nueva : W → I × W

namespace PuertoIdentidades

variable {W I : Type}

/-- El contrato de identidades. -/
structure Cumple (p : PuertoIdentidades W I) : Prop where
  /-- Hay al menos un mundo. -/
  hay_mundo : Nonempty W
  /-- La identidad entregada no se había entregado. -/
  es_nueva : ∀ w, (p.nueva w).1 ∉ p.usadas w
  /-- Queda como usada. -/
  queda_usada : ∀ w, (p.nueva w).1 ∈ p.usadas (p.nueva w).2
  /-- Y ninguna usada deja de estarlo. -/
  no_olvida : ∀ w, ∀ i ∈ p.usadas w, i ∈ p.usadas (p.nueva w).2

/-- Pedir `n` identidades seguidas. -/
def serie (p : PuertoIdentidades W I) (w : W) : Nat → List I
  | 0 => []
  | n + 1 => (p.nueva w).1 :: p.serie (p.nueva w).2 n

theorem serie_no_usadas (p : PuertoIdentidades W I) (h : p.Cumple) (n : Nat) :
    ∀ w, ∀ i ∈ p.serie w n, i ∉ p.usadas w := by
  induction n with
  | zero => intro w i hi; cases hi
  | succ n ih =>
    intro w i hi
    simp only [serie, List.mem_cons] at hi
    rcases hi with rfl | hi
    · exact h.es_nueva w
    · exact fun u => ih _ i hi (h.no_olvida w i u)

/-- Nunca se entrega dos veces la misma identidad. -/
theorem serie_sin_repetir (p : PuertoIdentidades W I) (h : p.Cumple) (n : Nat) (w : W) :
    (p.serie w n).Pairwise (· ≠ ·) := by
  induction n generalizing w with
  | zero => exact List.Pairwise.nil
  | succ n ih =>
    simp only [serie, List.pairwise_cons]
    refine ⟨?_, ih _⟩
    intro i hi e
    exact serie_no_usadas p h n _ i hi (e ▸ h.queda_usada w)

/-- Un contador, como en el modelo del grafo. -/
def referencia : PuertoIdentidades Nat Nat :=
  { usadas := fun n => List.range n, nueva := fun n => (n, n + 1) }

theorem referencia_cumple : referencia.Cumple := by
  refine ⟨⟨0⟩, ?_, ?_, ?_⟩
  · intro w; simp [referencia]
  · intro w; simp [referencia]
  · intro w i hi; simp [referencia] at *; exact Nat.lt_succ_of_lt hi

/-- El puerto de identidades sobre un mundo vacío no cumple. Es el caso del concilio. -/
theorem mundo_vacio_no_cumple {I : Type} (p : PuertoIdentidades Empty I) : ¬ p.Cumple :=
  fun h => h.hay_mundo.elim (fun w => nomatch w)

/-- Un puerto tramposo: entrega siempre la misma identidad. -/
def queRepite : PuertoIdentidades Nat Nat :=
  { usadas := fun n => List.range n, nueva := fun n => (0, n + 1) }

theorem queRepite_no_cumple : ¬ queRepite.Cumple := by
  intro h
  have a := h.es_nueva 1
  simp [queRepite] at a

/-- Y no hay forma de arreglarlo eligiendo otro `usadas`: ningún puerto que cumple entrega
    dos veces seguidas la misma identidad. -/
theorem no_repite (p : PuertoIdentidades W I) (h : p.Cumple) (w : W) :
    (p.nueva (p.nueva w).2).1 ≠ (p.nueva w).1 :=
  fun e => h.es_nueva _ (e ▸ h.queda_usada w)

end PuertoIdentidades

/-! ## Los seis juntos -/

/-- El módulo Puertos: una interfaz por cada cosa de afuera. Cada puerto tiene su propio
    mundo.

    ABIERTO: qué le hace un puerto al mundo de otro. Escribir un archivo en el disco cambia lo
    que git contesta sobre su estado. El spec no lo dice y aquí no se fija. -/
structure Puertos (I : Type) where
  MundoDisco : Type
  MundoMotor : Type
  MundoGit : Type
  MundoSintaxis : Type
  MundoReloj : Type
  MundoIdentidades : Type
  disco : PuertoDisco MundoDisco
  motor : PuertoMotor MundoMotor
  git : PuertoGit MundoGit
  sintaxis : PuertoSintaxis MundoSintaxis
  reloj : PuertoReloj MundoReloj
  identidades : PuertoIdentidades MundoIdentidades I

/-- El contrato del módulo: cada puerto cumple el suyo. -/
structure Puertos.Cumple {I : Type} (p : Puertos I) : Prop where
  disco : p.disco.Cumple
  motor : p.motor.Cumple
  git : p.git.Cumple
  sintaxis : p.sintaxis.Cumple
  reloj : p.reloj.Cumple
  identidades : p.identidades.Cumple

/-- El contrato se puede cumplir. -/
def Puertos.referencia : Puertos Nat :=
  { MundoDisco := Disco, MundoMotor := Base, MundoGit := Repo, MundoSintaxis := Gramaticas
    MundoReloj := Nat, MundoIdentidades := Nat
    disco := PuertoDisco.referencia, motor := PuertoMotor.referencia
    git := PuertoGit.referencia, sintaxis := PuertoSintaxis.referencia
    reloj := PuertoReloj.referencia, identidades := PuertoIdentidades.referencia }

theorem Puertos.referencia_cumple : Puertos.referencia.Cumple :=
  ⟨PuertoDisco.referencia_cumple, PuertoMotor.referencia_cumple, PuertoGit.referencia_cumple,
    PuertoSintaxis.referencia_cumple, PuertoReloj.referencia_cumple,
    PuertoIdentidades.referencia_cumple⟩

end SldbSpec
