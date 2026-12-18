import { describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import { EditorView, runScopeHandlers } from "@codemirror/view";
import { NOTE } from "@sldb/surface-core/__fixtures__/segmented-note";
import { SegmentTextEditor } from "./SegmentTextEditor";

function view(): EditorView {
  return EditorView.findFromDOM(screen.getByTestId("segment-text-editor").querySelector(".cm-editor") as HTMLElement)!;
}

const save = (v: EditorView) => runScopeHandlers(v, new KeyboardEvent("keydown", { key: "Enter", ctrlKey: true }), "editor");

describe("SegmentTextEditor", () => {
  it("carga el documento en segmentos y marca sus fields y sus anclas", async () => {
    render(<SegmentTextEditor data={NOTE} anchors={[{ id: "a1", start: 8, end: 12, label: "a1" }]} onPropose={() => {}} />);
    const host = screen.getByTestId("segment-text-editor");
    await waitFor(() => expect(host.textContent).toContain("gamma"));
    expect(view().state.doc.toString()).toBe(NOTE.text);
    const paths = [...host.querySelectorAll("[data-path]")].map((n) => n.getAttribute("data-path"));
    expect(paths).toEqual(expect.arrayContaining(["title", "body"]));
    expect([...host.querySelectorAll("[data-anchor]")].map((n) => n.textContent)).toEqual(["Beta"]);
    expect(host.querySelector(".wb-seg-anchor-label")?.textContent).toBe("a1");
  });

  it("un literal del template no se edita; un field sí, y Mod-Enter propone ese cambio", () => {
    const onPropose = vi.fn();
    render(<SegmentTextEditor data={NOTE} onPropose={onPropose} />);
    const v = view();
    v.dispatch({ changes: { from: 0, to: 2, insert: "## " } });
    expect(v.state.doc.toString()).toBe(NOTE.text);
    v.dispatch({ changes: { from: 13, to: 18, insert: "delta" } });
    expect(v.state.doc.toString()).toBe("# Alfa\n\nBeta delta\n");
    save(v);
    expect(onPropose).toHaveBeenCalledWith({ id: "n1", action: "update", model: "Note", fields: { body: "Beta delta" } });
  });

  it("escribir al final de un field lo agranda, no cae en el literal", () => {
    const onPropose = vi.fn();
    render(<SegmentTextEditor data={NOTE} onPropose={onPropose} />);
    const v = view();
    v.dispatch({ changes: { from: 6, insert: " uno" } });
    expect(v.state.doc.toString()).toBe("# Alfa uno\n\nBeta gamma\n");
    save(v);
    expect(onPropose).toHaveBeenCalledWith({ id: "n1", action: "update", model: "Note", fields: { title: "Alfa uno" } });
  });
});
