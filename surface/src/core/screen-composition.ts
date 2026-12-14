/**
 * Composición de pantalla sembrada por un paquete como documento del store
 * (`docs/architecture/surface-is-an-editor-contract.md`, Consequences): el compositor la lee
 * por la API y monta los editores que nombra, sin código por paquete.
 *
 * Formato (el payload del documento, sea el modelo que el paquete registre):
 * - `categories`: [{name, diagrams|items: [{id, title?, diagram_type?}]}] — el índice de la pantalla.
 * - paneles: o bien `panels: [{view, binds_to?}]`, o bien campos objeto `{view, binds_to?}`
 *   (p. ej. `graph_editor`/`text_editor`). `view` es una vista de surface (`diagram`, `source`);
 *   `binds_to` dice a qué se liga el panel (`selected_diagram`, `selected_node`).
 *
 * Es una lectura estructural: cualquier documento cuyo payload cumpla el formato es una
 * composición; sin categorías con ítems o sin paneles con vista, no lo es.
 */

export interface ScreenCompositionItem {
  id: string;
  title: string;
  diagram_type: string;
}

export interface ScreenCompositionCategory {
  name: string;
  items: ScreenCompositionItem[];
}

export interface ScreenCompositionPanel {
  view: string;
  /** A qué se liga el panel en la pantalla (`selected_diagram`, `selected_node`); `""` si no declara. */
  binds_to: string;
  /** Campo del payload del que salió el panel; en la forma `panels[]`, `"panels"`. */
  field: string;
}

export interface ScreenComposition {
  title: string;
  categories: ScreenCompositionCategory[];
  panels: ScreenCompositionPanel[];
  description: string;
}

function record(value: unknown): Record<string, unknown> | null {
  return value !== null && typeof value === "object" && !Array.isArray(value)
    ? (value as Record<string, unknown>)
    : null;
}

function str(value: unknown): string {
  return typeof value === "string" ? value : "";
}

function panelOf(value: unknown, field: string): ScreenCompositionPanel | null {
  const panel = record(value);
  if (!panel || !str(panel.view).trim()) return null;
  return { view: str(panel.view).trim(), binds_to: str(panel.binds_to).trim(), field };
}

function panelsOf(payload: Record<string, unknown>): ScreenCompositionPanel[] {
  if (Array.isArray(payload.panels)) {
    return payload.panels
      .map((panel) => panelOf(panel, "panels"))
      .filter((p): p is ScreenCompositionPanel => p !== null);
  }
  return Object.entries(payload)
    .map(([field, value]) => panelOf(value, field))
    .filter((p): p is ScreenCompositionPanel => p !== null);
}

function categoriesOf(payload: Record<string, unknown>): ScreenCompositionCategory[] {
  if (!Array.isArray(payload.categories)) return [];
  const categories: ScreenCompositionCategory[] = [];
  for (const raw of payload.categories) {
    const category = record(raw);
    const name = category ? str(category.name).trim() : "";
    const rawItems = category?.diagrams ?? category?.items;
    if (!category || !name || !Array.isArray(rawItems)) continue;
    const items = rawItems
      .map((rawItem) => {
        const item = record(rawItem);
        if (!item) return null;
        const id = str(item.id).trim();
        return id ? { id, title: str(item.title).trim() || id, diagram_type: str(item.diagram_type) } : null;
      })
      .filter((i): i is ScreenCompositionItem => i !== null);
    if (items.length > 0) categories.push({ name, items });
  }
  return categories;
}

/** La composición de pantalla que el payload declara, o `null` si el documento no es una. */
export function parseScreenComposition(payload: unknown): ScreenComposition | null {
  const doc = record(payload);
  if (!doc) return null;
  const categories = categoriesOf(doc);
  const panels = panelsOf(doc);
  if (categories.length === 0 || panels.length === 0) return null;
  // Un panel declarado sin vista invalida la forma `panels[]` a propósito (no se monta a medias).
  if (Array.isArray(doc.panels) && panels.length !== doc.panels.length) return null;
  return {
    title: str(doc.title).trim(),
    categories,
    panels,
    description: str(doc.description),
  };
}

export function isScreenComposition(payload: unknown): boolean {
  return parseScreenComposition(payload) !== null;
}
