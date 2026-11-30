/-
  Principio 5: los tipos salen de lo que entró.

  "Para entrar no se exige un tipo. Un modelo se puede declarar antes, como cualquier otra
  cosa, pero no es la puerta." (`docs/spec/principios/fundamentos.md`, principio 5)

  estructuras.md, "Modelo": "No es requisito para entrar. [...] Puede decir que no admite nada
  más que lo que nombra. Si no lo dice, lo que sobra entra igual."

  Que nada exige un tipo para entrar lo dice la firma de `Grafo.anclar` y de
  `Grafo.crearNodo` (`Operaciones.lean`): ninguna recibe un tipo ni un modelo.
-/
import SldbSpec.Operaciones
import SldbSpec.P3_Identidad

namespace SldbSpec

/-! ## El núcleo no trae tipos -/

/-- El grafo vacío está bien formado: el núcleo funciona sin ninguna clase, eje ni tipo de
    relación declarados (JP, 2026-11-27). -/
theorem vacio_bien : Grafo.vacio.Bien := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> intro x hx <;> simp [Grafo.vacio] at hx

/-- Se puede anclar sobre el grafo vacío, sin haber declarado nada antes. -/
theorem anclar_sin_tipos (au : Autor) (d : String) (hu : Nat) (r : String) (t : Nat) :
    (Grafo.vacio.anclar au d hu r t).1.Bien :=
  anclar_bien _ vacio_bien au d hu r t

/-! ## Lo que un modelo no declara entra igual -/

/-- Un modelo, visto solo en lo que este principio necesita: qué partes nombra y si es
    cerrado. -/
structure Modelo where
  nombra : List String
  cerrado : Bool
  deriving Repr

/-- Las partes de algo que el modelo no nombra. -/
def Modelo.sobran (m : Modelo) (partes : List String) : List String :=
  partes.filter (fun p => !m.nombra.contains p)

/-- Los hallazgos de comprobar algo contra un modelo: lo que sobra, solo si el modelo es
    cerrado. -/
def Modelo.hallazgos (m : Modelo) (partes : List String) : List String :=
  if m.cerrado then m.sobran partes else []

/-- Con un modelo que no se declaró cerrado, lo que sobra nunca es un hallazgo. -/
theorem abierto_no_reclama (m : Modelo) (partes : List String) (h : m.cerrado = false) :
    m.hallazgos partes = [] := by
  simp [Modelo.hallazgos, h]

/-- Comprobar contra un modelo no decide si algo entra: los hallazgos son una lista, no una
    puerta. Lo que sobra sigue estando en lo que entró. -/
theorem lo_que_sobra_entro (m : Modelo) (partes : List String) :
    ∀ p ∈ m.sobran partes, p ∈ partes := by
  intro p hp
  simp [Modelo.sobran, List.mem_filter] at hp
  exact hp.1

/-! ## Las jerarquías no se mezclan -/

/-- Las relaciones de un tipo dado. La jerarquía por la forma y la jerarquía por lo que algo
    es usan tipos de relación distintos (README, "Familias": "unas relaciones son de
    estructura y otras de significado"). -/
def Grafo.relsDeTipo (g : Grafo) (tipo : Ident) : List Relacion :=
  g.relaciones.filter (fun r => r.tipo == tipo)

/-- Agregar una relación de un tipo no cambia las de otro tipo: decir qué es algo no altera
    su forma, y al revés. Vale para cualquier par de ejes. -/
theorem ejes_independientes (g : Grafo) (tipoA tipoB o d : Ident) (h : tipoA ≠ tipoB) :
    (g.relacionar tipoA o d).1.relsDeTipo tipoB = g.relsDeTipo tipoB := by
  simp [Grafo.relacionar, Grafo.relsDeTipo, h]

/-!
## Abierto

- Variación, especialización, herencia y composición entre modelos: el spec las nombra y no
  dice sus reglas.
- El tipo por lo que algo es: propuesto como ontología en
  `docs/spec/mecanismos/modelo-semantico.md`. Tres puntos sin decidir
  (`docs/spec/mecanismos/modelo-semantico-comparacion.md`): si dominio y rango comprueban o
  deducen, si la forma de un texto y la forma de un grafo son la misma cosa, y cuánto
  interpreta el núcleo.
- El papel de un hecho (observación, requisito, decisión) y qué cambia cuando deja de calzar.
-/

end SldbSpec
