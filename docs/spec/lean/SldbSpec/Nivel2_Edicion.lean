/-
  Nivel 2: editar.

  "Sobre lo que se observó manda el archivo; sobre las consecuencias manda la red. Un cambio
  se aplica sobre la versión que se vio. Si mientras tanto alguien tocó otra parte del
  archivo, eso se conserva. Si tocó la misma, hay un choque, y se muestra."
  (`docs/spec/principios/README.md`, "Entrar y volver a salir")

  `docs/spec/principios/criterios.md`, "Del nivel 2: editar": un cambio vale o no vale sin
  importar por qué entrada se pidió; se propone, se comprueba, y solo si pasa se escribe.
-/
import SldbSpec.Basico

namespace SldbSpec

/-! ## Escribir sobre la versión que se vio -/

/-- Un documento visto por partes: cada parte tiene una clave y un contenido. -/
abbrev Partes (K C : Type) := K → C

/-- Lo que resulta en una parte al juntar dos ediciones. -/
inductive Fusion (C : Type) where
  | queda (c : C)
  | choque (mio suyo : C)
  deriving DecidableEq, Repr

/-- Juntar mi edición con la de otro, las dos hechas sobre la misma versión `base`. -/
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

/-- Si nadie tocó nada, queda la base. -/
theorem fusion_sin_cambios {K C : Type} [DecidableEq C] (base : Partes K C) (k : K) :
    fusionar base base base k = .queda (base k) := by
  simp [fusionar]

/-! ## Proponer, comprobar, escribir -/

/-- Por dónde se pide un cambio. -/
inductive Entrada where
  | cli | mcp | http | web
  deriving DecidableEq, Repr

/-- Pedir un cambio: se calcula cómo quedaría, se comprueba, y solo si pasa se escribe. La
    entrada no participa. -/
def pedir (_e : Entrada) (comprueba : Grafo → Bool) (cambio : Grafo → Grafo) (g : Grafo) :
    Grafo :=
  if comprueba (cambio g) then cambio g else g

/-- Un cambio vale o no vale sin importar por qué entrada se pidió. -/
theorem pedir_igual_por_toda_entrada (e1 e2 : Entrada) (comprueba : Grafo → Bool)
    (cambio : Grafo → Grafo) (g : Grafo) :
    pedir e1 comprueba cambio g = pedir e2 comprueba cambio g := rfl

/-- Si la comprobación falla, el grafo queda como estaba. -/
theorem pedir_rechazado_no_cambia (e : Entrada) (comprueba : Grafo → Bool)
    (cambio : Grafo → Grafo) (g : Grafo) (h : comprueba (cambio g) = false) :
    pedir e comprueba cambio g = g := by
  simp [pedir, h]

/-- Lo que queda escrito siempre pasó la comprobación, o es el grafo anterior. -/
theorem pedir_solo_comprobado (e : Entrada) (comprueba : Grafo → Bool)
    (cambio : Grafo → Grafo) (g : Grafo) :
    pedir e comprueba cambio g = g ∨ comprueba (pedir e comprueba cambio g) = true := by
  by_cases h : comprueba (cambio g) = true
  · right; simp [pedir, h]
  · left; simp [pedir, h]

/-!
## Abierto

- "Sobre lo observado manda el archivo." El modelo guarda cada observación como un hecho y no
  borra las viejas (principio 7). Falta decir cuál es el valor actual de una parte cuando hay
  varias observaciones: aquí se asume que es la del ancla más reciente
  (`P7_Sosten.lean`, `movido`), y el spec no lo dice con esas palabras.
- La escritura toca dos mundos, el grafo y el archivo. Aquí solo el grafo es atómico. El
  archivo está afuera y cualquiera lo edita: que los dos cambien juntos no se puede prometer.
  Lo que sí se puede comprobar es `fusionar` sobre la versión vista.
- Cómo se resuelve un choque no está dicho (criterios.md, "Casos que estos criterios no
  deciden").
-/

end SldbSpec
