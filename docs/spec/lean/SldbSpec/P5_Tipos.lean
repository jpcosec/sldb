/-
  Principio 5: los tipos salen de lo que entró.

  "Para entrar no se exige un tipo. Un modelo se puede declarar antes, como cualquier otra
  cosa, pero no es la puerta." (`docs/spec/principios/fundamentos.md`, principio 5)

  Que nada exige un tipo para entrar lo dice la firma de las operaciones: ni `anclar` ni
  `crearNodo` reciben un tipo o un modelo (`Operaciones.lean`).
-/
import SldbSpec.Pasos
import SldbSpec.P3_Identidad

namespace SldbSpec

/-! ## El núcleo no trae tipos -/

/-- Se puede anclar sobre el grafo vacío, sin haber declarado ninguna clase, eje ni tipo de
    relación, y el resultado está bien formado (JP, 2026-11-27: el núcleo no les pone nombre a
    los nodos). -/
theorem anclar_sin_tipos (au : Autor) (d c : String) (hu : Nat) (r : String)
    (hau : au.esCalculo = false) :
    let g := Grafo.vacio.paso (.suma (.anclar au d c hu r))
    g.Bien ∧ g.nodos = [0] ∧ g.relaciones = [] := by
  refine ⟨paso_bien _ vacio_bien _, ?_, ?_⟩
  · simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hau, Grafo.vacio]
  · simp [Grafo.paso, Grafo.aplicar, OpSuma.delta, hau, Grafo.vacio]

/-! ## Decir qué es algo no cambia cómo es -/

/-- Las relaciones de un tipo dado. -/
def Grafo.relsDeTipo (g : Grafo) (tipo : Ident) : List Relacion :=
  g.relaciones.filter (fun r => r.tipo == tipo)

/-- Agregar una relación de un tipo no toca las relaciones de otro tipo.

    Es menos de lo que el spec dice. El spec dice que "una relación es de estructura o de
    significado, y las dos clases no se mezclan" (estructuras.md, "Relación"). Para decir eso
    hace falta que un tipo de relación tenga una clase, y que la tenga una sola. Eso es el
    modelo del grafo, que está sin decidir (ver "Abierto"). -/
theorem relacionar_no_toca_otro_tipo (g : Grafo) (au : Autor) (tipoA tipoB o d : Ident)
    (h : tipoA ≠ tipoB) :
    (g.paso (.suma (.relacionar au tipoA o d))).relsDeTipo tipoB = g.relsDeTipo tipoB := by
  simp only [Grafo.paso, Grafo.aplicar, OpSuma.delta, Grafo.relsDeTipo]
  split <;> simp [Delta.nada, h]

/-!
## Abierto

Casi todo este principio depende de decisiones que no están tomadas. No se tradujo:

- **Qué es un modelo.** estructuras.md dice que es un nodo con sus relaciones, que dice qué
  tomar al entrar y cómo proyectar al salir. La primera versión lo traducía como una lista de
  nombres fuera del grafo, y el concilio lo rechazó con razón. Traducirlo bien necesita lo
  mismo que las reglas: un contenido interpretable dentro del grafo.
- **Modelo cerrado: hallazgo o puerta.** estructuras.md: "puede decir que no admite nada más
  que lo que nombra. Si no lo dice, lo que sobra entra igual". Si el modelo es cerrado y algo
  sobra, ¿entra y se informa, o no entra? `docs/spec/principios/criterios.md` dice "es error
  solo si el modelo dice que no se admite nada más", y no dice si un error impide entrar.
- **Variación, especialización, herencia y composición**: el spec las nombra y no da reglas.
- **El tipo por lo que algo es**: propuesto como ontología
  (`docs/spec/mecanismos/modelo-semantico.md`), con tres puntos sin decidir
  (`docs/spec/mecanismos/modelo-semantico-comparacion.md`).
- **El papel de un hecho** (observación, requisito, decisión) y qué cambia cuando deja de
  calzar.
- **"Cada cosa se dice una vez, en su eje."** El cruce está en `P8_Consulta.lean`; que algo
  esté dicho una sola vez no está traducido.
-/

end SldbSpec
