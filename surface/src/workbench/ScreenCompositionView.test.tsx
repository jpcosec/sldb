import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import type { SldbClient } from "../core/client";
import type { GraphDocument, NotationNode, ResolvedNotationView } from "../core/contract";
import { parseScreenComposition } from "../core/screen-composition";
import { ScreenCompositionView } from "./ScreenCompositionView";

/** Un paquete sintético siembra esta composición como documento del store (categorías con
 * diagramas, editor de grafo y editor de texto ligado al nodo seleccionado), sin código de
 * surface por paquete: el payload es el formato de `core/screen-composition`. */
const seededPayload = {
  title: "Catálogo sintético",
  categories: [
    {
      name: "Flujos",
      diagrams: [
        { id: "spec-flujo", title: "Flujo principal", diagram_type: "activity" },
        { id: "spec-revision", title: "Revisión", diagram_type: "activity" },
      ],
    },
  ],
  graph_editor: { view: "diagram", binds_to: "selected_diagram" },
  text_editor: { view: "source", binds_to: "selected_node" },
};

const BODY = "Alfa beta gamma delta epsilon zeta.";
const documents: GraphDocument[] = [
  { id: "spec-flujo", model_name: "SpecDoc", path: "flujo.md", payload: { title: "Flujo principal" } },
  { id: "spec-revision", model_name: "SpecDoc", path: "revision.md", payload: { title: "Revisión" } },
  { id: "src-01", model_name: "FuenteDoc", path: "src.md", payload: { title: "Acta", body: BODY } },
  { id: "a-1", model_name: "AtomDoc", path: "a1.md", payload: { title: "Uno", source: "FuenteDoc:src-01", quote: "beta gamma", status: "confirmado" } },
];

function node(element: string): NotationNode {
  return {
    doc: "src-01",
    element,
    title: element,
    kind: "step",
    collection: "nodes",
    data: {},
    glyph: "GlyphDoc:activity.step",
    shape: "rounded-box",
    function: "",
    label: element,
    label_style: "",
    keyword: "",
    compartments: [],
    markers: [],
    refs: [],
    style: {},
  };
}

const notationView: ResolvedNotationView = {
  spec: "spec-flujo",
  title: "Flujo principal",
  diagram_type: "activity",
  notation: "activity",
  palette: "default",
  level: "x",
  layout: { kind: "layered", direction: "TB" },
  nodes: [node("ingreso")],
  links: [],
  fragments: [],
  skipped: [],
  legend: { glyphs: [], links: [], kinds: [] },
};

function fakeClient(): SldbClient {
  return {
    notationView: vi.fn().mockResolvedValue(notationView),
    getEdges: vi.fn().mockResolvedValue([]),
    document: vi.fn().mockResolvedValue({ id: "src-01", model_name: "FuenteDoc", path: "src.md", payload: { title: "Acta", body: BODY } }),
    rank: vi.fn().mockResolvedValue({ status: "ok", hits: [] }),
    createDocument: vi.fn().mockResolvedValue({ ok: true, id: "x", version: "1" }),
  } as unknown as SldbClient;
}

function renderComposition() {
  const composition = parseScreenComposition(seededPayload);
  expect(composition).not.toBeNull();
  const client = fakeClient();
  render(
    <ScreenCompositionView
      client={client}
      composition={composition!}
      documents={documents}
      onNavigateToDoc={vi.fn()}
      onNavigateToSource={vi.fn()}
    />,
  );
  return { client };
}

describe("ScreenCompositionView", () => {
  it("abre la composición sembrada con sus editores: el grafo y el texto del nodo seleccionado", async () => {
    renderComposition();
    expect(screen.getByText("Catálogo sintético")).toBeTruthy();
    expect(screen.getByText("Flujos")).toBeTruthy();
    // El editor de grafo se monta sobre el primer diagrama de la categoría.
    await waitFor(() => expect(screen.getByTestId("spec2viz-inspector-view")).toBeTruthy());
    await waitFor(() => expect(screen.getByTestId("notation-svg")).toBeTruthy());
    // El editor de texto se monta ligado al nodo que el grafo selecciona (src-01).
    await waitFor(() => expect(screen.getByTestId("source-anchoring-view")).toBeTruthy());
    await waitFor(() =>
      expect(screen.getByTestId("prosemirror-source-viewer").textContent).toContain("epsilon"),
    );
  });

  it("elegir otro diagrama de la categoría cambia el que muestra el editor de grafo", async () => {
    const { client } = renderComposition();
    await waitFor(() => expect(screen.getByTestId("notation-svg")).toBeTruthy());
    fireEvent.click(screen.getAllByTestId("screen-composition-item").find((b) => b.getAttribute("data-item-id") === "spec-revision")!);
    await waitFor(() => expect(client.notationView).toHaveBeenCalledWith("spec-revision"));
  });
});
