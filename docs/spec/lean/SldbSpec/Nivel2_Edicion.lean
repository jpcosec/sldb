/-
  Nivel 2: editar.

  "Sobre lo que se observó manda el archivo; sobre las consecuencias manda la red. Un cambio
  se aplica sobre la versión que se vio. Si mientras tanto alguien tocó otra parte del
  archivo, eso se conserva. Si tocó la misma, hay un choque, y se muestra."
  (`docs/spec/principios/README.md`, "Entrar y volver a salir")

  `docs/spec/principios/criterios.md`, "Del nivel 2: editar": un cambio vale o no vale sin
  importar por qué entrada se pidió; se propone, se comprueba, y solo si pasa se escribe.
-/
import SldbSpec.Pasos
import SldbSpec.P7_NadaSeBorra
import SldbSpec.P6_Autoria

namespace SldbSpec

/-! ## Proponer, comprobar, escribir -/

/-- Pedir un cambio: se calcula cómo quedaría el grafo, se comprueba, y solo si pasa se
    escribe. Lo que se pide es una operación del conjunto cerrado, no una función cualquiera.

    No hay parámetro de entrada (línea de comandos, servidor, editor): el resultado no puede
    depender de por dónde se pidió, porque la operación no lo recibe. -/
def Grafo.pedir (g : Grafo) (comprueba : Grafo → Bool) (op : Op) : Grafo :=
  if comprueba (g.paso op) then g.paso op else g

/-- Si la comprobación falla, el grafo queda exactamente como estaba. -/
theorem pedir_rechazado (g : Grafo) (comprueba : Grafo → Bool) (op : Op)
    (h : comprueba (g.paso op) = false) : g.pedir comprueba op = g := by
  simp [Grafo.pedir, h]

/-- Lo que queda después de pedir es el grafo anterior o un grafo que pasó la comprobación. -/
theorem pedir_solo_comprobado (g : Grafo) (comprueba : Grafo → Bool) (op : Op) :
    g.pedir comprueba op = g ∨ comprueba (g.pedir comprueba op) = true := by
  by_cases h : comprueba (g.paso op) = true
  · right; simp [Grafo.pedir, h]
  · left; simp [Grafo.pedir, h]

/-- Pedir no puede borrar lo observado ni lo declarado, compruebe lo que compruebe: lo más
    que hace es un paso. -/
theorem pedir_firmes (g : Grafo) (comprueba : Grafo → Bool) (op : Op) (h : Hecho)
    (hm : h ∈ g.hechos) (hf : h.firme = true) : h ∈ (g.pedir comprueba op).hechos := by
  simp only [Grafo.pedir]
  split
  · exact paso_firmes g op h hm hf
  · exact hm

/-- Pedir conserva un grafo bien formado y la autoría. -/
theorem pedir_bien (g : Grafo) (b : g.Bien) (comprueba : Grafo → Bool) (op : Op) :
    (g.pedir comprueba op).Bien := by
  simp only [Grafo.pedir]
  split
  · exact paso_bien g b op
  · exact b

theorem pedir_autoria (g : Grafo) (ha : g.autoriaBien) (comprueba : Grafo → Bool) (op : Op) :
    (g.pedir comprueba op).autoriaBien := by
  simp only [Grafo.pedir]
  split
  · exact paso_autoria g op ha
  · exact ha

/-! ## Escribir sobre la versión que se vio -/

/-- Un documento visto por partes: cada parte tiene una clave y un contenido. -/
abbrev Partes (K C : Type) := K → C

/-- Lo que resulta en una parte al juntar dos ediciones. -/
inductive Fusion (C : Type) where
  | queda (c : C)
  | choque (mio suyo : C)
  deriving DecidableEq, Repr

/-- Juntar mi edición con la de otro, las dos hechas sobre la misma versión `base`.

    DECISIÓN PENDIENTE (concilio, etapa 1): si los dos dejamos lo mismo en la misma parte,
    aquí no hay choque. El spec dice "si tocó la misma, hay un choque". -/
def fusionar {K C : Type} [DecidableEq C] (base mio suyo : Partes K C) : K → Fusion C :=
  fun k =>
    if mio k = base k then .queda (suyo k)
    else if suyo k = base k then .queda (mio k)
    else if mio k = suyo k then .queda (mio k)
    else .choque (mio k) (suyo k)

/-- Lo que el otro tocó en una parte que yo no toqué se conserva. -/
theorem fusion_conserva_lo_ajeno {K C : Type} [DecidableEq C] (base mio suyo : Partes K C)
    (k : K) (h : mio k = base k) : fusionar base mio suyo k = .queda (suyo k) := by
  simp [fusionar, h]

/-- Lo que yo toqué en una parte que el otro no tocó queda como lo dejé. -/
theorem fusion_conserva_lo_mio {K C : Type} [DecidableEq C] (base mio suyo : Partes K C)
    (k : K) (h : suyo k = base k) : fusionar base mio suyo k = .queda (mio k) := by
  simp only [fusionar]
  by_cases hm : mio k = base k
  · simp [hm, h]
  · simp [hm, h]

/-- Si los dos tocamos la misma parte y dejamos cosas distintas, hay choque, y el choque
    trae las dos versiones. No gana nadie en silencio. -/
theorem fusion_muestra_choque {K C : Type} [DecidableEq C] (base mio suyo : Partes K C)
    (k : K) (hm : mio k ≠ base k) (hs : suyo k ≠ base k) (hd : mio k ≠ suyo k) :
    fusionar base mio suyo k = .choque (mio k) (suyo k) := by
  simp [fusionar, hm, hs, hd]

/-- Nunca queda en una parte algo que no puso ninguno de los dos ni estaba en la base. -/
theorem fusion_no_inventa {K C : Type} [DecidableEq C] (base mio suyo : Partes K C) (k : K)
    (c : C) (h : fusionar base mio suyo k = .queda c) : c = mio k ∨ c = suyo k := by
  simp only [fusionar] at h
  split at h
  · cases h; exact Or.inr rfl
  · split at h
    · cases h; exact Or.inl rfl
    · split at h
      · cases h; exact Or.inl rfl
      · cases h

/-!
## Abierto

- **Reconocer una parte.** `fusionar` supone que las tres versiones tienen las mismas claves:
  que ya se sabe cuál parte es cuál. No cubre partes que se insertan, se borran o cambian de
  orden. Y nada une `base` con lo que el ancla vio. Decir con qué se reconoce una parte al
  volver a entrar es el punto más duro que quedó abierto: la identidad no depende del
  contenido ni de la posición, y no se escribe nada en el archivo.
- **"Sobre lo observado manda el archivo."** El modelo guarda cada observación como un hecho
  y no borra las viejas. Asume que el valor actual de una parte es el del ancla vigente
  (`Grafo.anclaVigente`). El spec no lo dice con esas palabras.
- **Dos mundos.** Aquí solo el grafo cambia entero o no cambia. El archivo está afuera y
  cualquiera lo edita: que los dos cambien juntos no se puede prometer.
- **La comprobación es una función de Lean**, no una regla de la red (ver `P4_Accion.lean`).
- **Modelo cerrado.** Si lo que sobra es un hallazgo o impide escribir (`P5_Tipos.lean`).
  `pedir` es una puerta; un hallazgo no.
- Cómo se resuelve un choque.
-/

end SldbSpec
