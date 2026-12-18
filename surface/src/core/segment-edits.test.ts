// @vitest-environment node
import { describe, expect, it } from "vitest";
import { NOTE } from "./__fixtures__/segmented-note";
import type { Segment } from "./contract";
import { editableSpans, fieldChange } from "./segment-edits";

describe("segment-edits", () => {
  it("los tramos editables son los fields de texto del documento", () => {
    expect(editableSpans(NOTE.segments).map((s) => [s.path, NOTE.text.slice(s.start, s.end)])).toEqual([
      ["title", "Alfa"],
      ["body", "Beta gamma"],
    ]);
  });

  it("un field no editable, de otra fuente o que no es texto queda fuera", () => {
    const [, title, , body] = NOTE.segments as [Segment, Segment, Segment, Segment];
    const segments = [
      { ...title, editable: false },
      { ...body, source: { doc: "Other:x", path: "body", model: "Other" } },
      { ...body, path: "count", value: 3 },
    ] as Segment[];
    expect(editableSpans(segments)).toEqual([]);
  });

  it("el cambio lleva solo los fields que cambiaron, por ruta", () => {
    expect(fieldChange(NOTE, [{ path: "title", text: "Alfa" }, { path: "body", text: "Beta delta" }])).toEqual({
      id: "n1", action: "update", model: "Note", fields: { body: "Beta delta" },
    });
    expect(fieldChange(NOTE, [{ path: "title", text: "Alfa" }])).toBeNull();
  });
});
