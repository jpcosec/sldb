/**
 * Composición de operaciones: qué componente de surface atiende cada operación de la
 * taxonomía de comandos de sldb (`docs/architecture/command-taxonomy.md`, columna
 * "Operación"). Es un documento del store, como la composición de pantalla
 * (`screen-composition`): el compositor lo lee por la API y monta el componente que
 * nombra, sin código por operación.
 *
 * Formato (el payload del documento, sea el modelo que lo declare):
 * `operations: [{operation, component, binds_to?}]`. `component` es un nombre del catálogo
 * de componentes de la superficie; `binds_to` dice de dónde sale el argumento de la
 * operación (`selected_document`, por ejemplo). Es una lectura estructural: un payload
 * sin `operations` con `operation` y `component` no es una composición de operaciones.
 */

export interface OperationBinding {
  operation: string;
  component: string;
  /** De dónde sale el argumento de la operación; `""` si no declara. */
  binds_to: string;
}

export interface OperationComposition {
  operations: OperationBinding[];
}

const text = (value: unknown) => (typeof value === "string" ? value.trim() : "");

/** La composición de operaciones de un payload; null si no tiene ninguna asignación válida. */
export function parseOperationComposition(payload: unknown): OperationComposition | null {
  const raw = (payload as { operations?: unknown } | null)?.operations;
  if (!Array.isArray(raw)) return null;
  const operations = raw.flatMap((item): OperationBinding[] => {
    const entry = (item ?? {}) as Record<string, unknown>;
    const operation = text(entry.operation);
    const component = text(entry.component);
    return operation && component ? [{ operation, component, binds_to: text(entry.binds_to) }] : [];
  });
  return operations.length ? { operations } : null;
}

/** La asignación de una operación; null si la composición no la asigna. */
export function bindingFor(composition: OperationComposition, operation: string): OperationBinding | null {
  return composition.operations.find((binding) => binding.operation === operation) ?? null;
}
