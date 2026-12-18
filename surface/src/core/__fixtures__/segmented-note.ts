import type { DocumentSegments, Segment } from "../contract";

const base = { marker: "rev", traits: [], display: "inline", source: null, children: [] } as const;
const literal = (start: number, text: string): Segment => ({ type: "literal", start, end: start + text.length, text });
const field = (path: string, start: number, text: string): Segment =>
  ({ ...base, type: "field", path, start, end: start + text.length, text, value: text, editable: true }) as unknown as Segment;

/** `# Alfa\n\nBeta gamma\n`: dos fields de texto entre literales del template. */
export const NOTE: DocumentSegments = {
  id: "Note:n1",
  doc: "n1",
  model: "Note",
  path: "notes/n1.md",
  text: "# Alfa\n\nBeta gamma\n",
  canonical: true,
  payload: { title: "Alfa", body: "Beta gamma" },
  segments: [literal(0, "# "), field("title", 2, "Alfa"), literal(6, "\n\n"), field("body", 8, "Beta gamma"), literal(18, "\n")],
};
