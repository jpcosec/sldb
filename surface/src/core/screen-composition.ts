/**
 * Composición de pantalla sembrada por un paquete como documento del store
 * (`docs/architecture/surface-is-an-editor-contract.md`, Consequences): el compositor la lee
 * por la API y monta los editores que nombra, sin código por paquete.
 *
 * Formato (el payload del documento, sea el modelo que el paquete registre):
 * - `categories`: [{name, diagrams|items: [{id, title?, diagram_type?, label?, description?,
 *    notes?, tags?, src?}]}] — el índice de la pantalla. `label` es el rótulo corto del índice
 *    (si falta, se muestra `title`); `description`/`notes`/`tags` describen el ítem seleccionado;
 *    `src` declara una vista sin spec (imagen, mmd o puml) que se muestra en línea, solo lectura.
 * - paneles: o bien `panels: [{view, binds_to?}]`, o bien campos objeto `{view, binds_to?}`
 *   (p. ej. `graph_editor`/`text_editor`). `view` es una vista de surface (`diagram`, `source`);
 *   `binds_to` dice a qué se liga el panel (`selected_diagram`, `selected_node`).
 *
 * Es una lectura estructural: cualquier documento cuyo payload cumpla el formato es una
 * composición; sin categorías con ítems o sin paneles con vista, no lo es.
 */

import type { Edge, GraphDocument } from "./contract";

export interface ScreenCompositionItem {
  id: string;
  title: string;
  diagram_type: string;
  /** Rótulo corto para el índice; `title` si el ítem no declara uno. */
  label: string;
  description: string;
  notes: string;
  tags: string[];
  /** Vista en línea sin spec (ruta de imagen/mmd/puml, o el texto inline); `""` si es un spec. */
  src: string;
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

function stringList(value: unknown): string[] {
  if (typeof value === "string") return value.trim() ? [value.trim()] : [];
  if (!Array.isArray(value)) return [];
  return value.filter((v): v is string => typeof v === "string" && v.trim() !== "").map((v) => v.trim());
}

function notesOf(item: Record<string, unknown>): string {
  const raw = item.notes ?? item.note;
  if (Array.isArray(raw)) return stringList(raw).join("\n");
  return str(raw).trim();
}

/** El ítem tal como lo declara la categoría, con los opcionales ya normalizados. */
function itemOf(rawItem: unknown): ScreenCompositionItem | null {
  const item = record(rawItem);
  if (!item) return null;
  const id = str(item.id).trim();
  if (!id) return null;
  return {
    id,
    title: str(item.title).trim() || id,
    diagram_type: str(item.diagram_type),
    label: str(item.label ?? item.rotulo).trim(),
    description: str(item.description).trim(),
    notes: notesOf(item),
    tags: stringList(item.tags),
    src: str(item.src ?? item.diagram_src).trim(),
  };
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
    const items = rawItems.map(itemOf).filter((i): i is ScreenCompositionItem => i !== null);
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

// ---------------------------------------------------------------- átomos del ítem

function bareRef(ref: string): string {
  const i = ref.indexOf(":");
  return (i >= 0 ? ref.slice(i + 1) : ref).trim();
}

function collectStrings(value: unknown, out: string[] = []): string[] {
  if (typeof value === "string") out.push(value);
  else if (Array.isArray(value)) value.forEach((v) => collectStrings(v, out));
  else { const rec = record(value); if (rec) Object.values(rec).forEach((v) => collectStrings(v, out)); }
  return out;
}

/** Valores de los campos de un payload que nombran a otro documento (spec, nodo, refs, origen). */
function refFieldValues(payload: Record<string, unknown>): unknown[] {
  return Object.entries(payload)
    .filter(([key]) => /spec|node|nodo|ref|atom|source|provenance|fuente/i.test(key))
    .map(([, value]) => value);
}

/**
 * Átomos ligados al ítem (su SpecDoc) o a su nodo seleccionado: por una arista de la API que los
 * une, porque el payload del spec/nodo los nombra, o porque el propio átomo nombra al spec/nodo
 * en un campo de referencia. Sin aristas ni referencias no se inventa ningún enlace.
 */
export function atomsLinkedToItem(
  itemId: string,
  nodeDocId: string | null,
  documents: GraphDocument[],
  edges: Edge[],
): GraphDocument[] {
  const targets = new Set([bareRef(itemId), ...(nodeDocId ? [bareRef(nodeDocId)] : [])].filter(Boolean));
  const atoms = documents.filter((d) => d.model_name.toLowerCase().includes("atom"));
  const atomIds = new Set(atoms.map((a) => a.id));
  const byEdge = new Set<string>();
  for (const edge of edges) {
    const ends = [bareRef(edge.source), bareRef(edge.target)];
    if (ends.some((e) => targets.has(e))) ends.forEach((e) => atomIds.has(e) && byEdge.add(e));
  }
  const originRefs = documents
    .filter((d) => targets.has(d.id))
    .flatMap((d) => collectStrings(d.payload).map(bareRef));
  return atoms.filter(
    (atom) =>
      byEdge.has(atom.id) ||
      originRefs.includes(atom.id) ||
      refFieldValues(atom.payload).some((v) => collectStrings(v).some((s) => targets.has(bareRef(s)))),
  );
}
