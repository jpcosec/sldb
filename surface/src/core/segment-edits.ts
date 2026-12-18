/**
 * Lo que el editor de texto puede tocar de un documento en segmentos, y el cambio que
 * propone. Un tramo editable es un field de texto del propio documento (una pieza
 * compuesta escribe en otro documento y queda fuera); un literal del template no se edita.
 * El cambio es `{id, action: "update", model, fields: {ruta: texto}}`, que sldb traduce
 * al payload completo (`/changes/propose`).
 */

import type { DocumentSegments, ProposedChange, Segment } from "./contract";

export interface EditableSpan {
  path: string;
  start: number;
  end: number;
  text: string;
}

/** Un ancla sobre el texto renderizado: `body[start:end]` y cómo se nombra. */
export interface TextAnchor {
  id: string;
  start: number;
  end: number;
  label: string;
}

/** Los fields de texto editables del documento, en orden, sin los de piezas compuestas. */
export function editableSpans(segments: Segment[]): EditableSpan[] {
  return segments.flatMap((segment): EditableSpan[] => {
    if (segment.type !== "field") return [];
    if (segment.children.length) return editableSpans(segment.children);
    if (!segment.editable || segment.source || typeof segment.value !== "string") return [];
    return [{ path: segment.path, start: segment.start, end: segment.end, text: segment.text }];
  });
}

/** El cambio que deja cada field en su texto nuevo; null si ninguno cambió. */
export function fieldChange(data: DocumentSegments, edited: { path: string; text: string }[]): ProposedChange | null {
  const before = new Map(editableSpans(data.segments).map((span) => [span.path, span.text]));
  const changed = edited.filter((edit) => before.has(edit.path) && before.get(edit.path) !== edit.text);
  if (!changed.length) return null;
  return { id: data.doc, action: "update", model: data.model, fields: Object.fromEntries(changed.map((e) => [e.path, e.text])) };
}
