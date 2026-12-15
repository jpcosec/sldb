import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import type { SldbClient } from "@sldb/surface-core/client";
import type { GraphDocument, NotationNode, ResolvedNotationView } from "@sldb/surface-core/contract";
import { parseScreenComposition } from "@sldb/surface-core/screen-composition";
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
        {
          id: "spec-flujo", title: "Flujo principal", diagram_type: "activity", label: "Flujo",
          description: "El flujo de ingreso de punta a punta.", notes: "Revisar con el dueño.\nCierra el viernes.",
          tags: ["flujo", "ingreso"],
        },
        { id: "spec-revision", title: "Revisión", diagram_type: "activity", tags: ["revision"] },
        { id: "vista-solo-src", title: "Mapa suelto", src: "vistas/mapa.mmd", tags: ["flujo"] },
        { id: "vista-imagen", title: "Plano", src: "vistas/plano.png", tags: ["plano"] },
      ],
    },
  ],
  graph_editor: { view: "diagram", binds_to: "selected_diagram" },
  text_editor: { view: "source", binds_to: "selected_node" },
};

const BODY = "Alfa beta gamma delta epsilon zeta.";
const documents: GraphDocument[] = [
  { id: "spec-flujo", model_name: "SpecDoc", path: "flujo.md", payload: { title: "Flujo principal", atom_refs: ["AtomDoc:a-2"] } },
  { id: "spec-revision", model_name: "SpecDoc", path: "revision.md", payload: { title: "Revisión" } },
  { id: "vista-solo-src", model_name: "VistaDoc", path: "vistas/mapa.mmd", payload: { title: "Mapa suelto", body: "graph TD\n  A-->B" } },
  { id: "src-01", model_name: "FuenteDoc", path: "src.md", payload: { title: "Acta", body: BODY } },
  { id: "a-1", model_name: "AtomDoc", path: "a1.md", payload: { title: "Uno", kind: "hecho", source: "FuenteDoc:src-01", quote: "beta gamma", status: "confirmado" } },
  { id: "a-2", model_name: "AtomDoc", path: "a2.md", payload: { title: "Dos", kind: "decision", quote: "gamma delta", status: "confirmado" } },
  { id: "a-otro", model_name: "AtomDoc", path: "ao.md", payload: { title: "Ajeno", kind: "riesgo", quote: "nada que ver", status: "propuesto" } },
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
    getEdges: vi.fn().mockImplementation(async (gid?: string) =>
      gid === "SpecDoc:spec-flujo"
        ? [{ id: "e1", source: "SpecDoc:spec-flujo", target: "AtomDoc:a-1", type: "references", origin: "field", relationDoc: null }]
        : [],
    ),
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

function itemButton(id: string): HTMLElement {
  return screen.getAllByTestId("screen-composition-item").find((b) => b.getAttribute("data-item-id") === id)!;
}

describe("ScreenCompositionView", () => {
  it("muestra por ítem seleccionado su rótulo, descripción, notas y etiquetas como badges", async () => {
    renderComposition();
    // El índice navega con el rótulo corto; el detalle muestra el título completo.
    expect(itemButton("spec-flujo").textContent).toContain("Flujo");
    expect(screen.getByTestId("screen-composition-item-label").textContent).toBe("Flujo");
    expect(screen.getByTestId("screen-composition-item-description").textContent).toContain("El flujo de ingreso");
    expect(screen.getByTestId("screen-composition-item-notes").textContent).toContain("Revisar con el dueño.");
    expect(screen.getByTestId("screen-composition-item-detail").textContent).toContain("Flujo principal");
    const badges = screen.getAllByTestId("screen-composition-tag").map((b) => b.getAttribute("data-tag"));
    expect(badges).toEqual(["flujo", "ingreso"]);
    expect(screen.getAllByTestId("screen-composition-index-tag").map((b) => b.getAttribute("data-tag"))).toContain("ingreso");
    await waitFor(() => expect(screen.getByTestId("notation-svg")).toBeTruthy());
  });

  it("el filtro por etiqueta reduce el índice a los ítems con esa etiqueta", async () => {
    renderComposition();
    await waitFor(() => expect(screen.getByTestId("notation-svg")).toBeTruthy());
    fireEvent.change(screen.getByTestId("screen-composition-tag-filter"), { target: { value: "revision" } });
    expect(screen.getAllByTestId("screen-composition-item").map((b) => b.getAttribute("data-item-id"))).toEqual(["spec-revision"]);
  });

  it("los átomos ligados al spec aparecen en el detalle y los ajenos no", async () => {
    renderComposition();
    await waitFor(() =>
      expect(screen.getAllByTestId("screen-composition-atom").map((b) => b.getAttribute("data-atom-id"))).toContain("a-1"),
    );
    const ids = screen.getAllByTestId("screen-composition-atom").map((b) => b.getAttribute("data-atom-id"));
    expect(ids).toContain("a-2");
    expect(ids).not.toContain("a-otro");
    expect(screen.getByTestId("screen-composition-atoms").textContent).toContain("beta gamma");
  });

  it("una vista solo-src se muestra en línea, solo lectura y con su aviso, sin montar el editor de grafo", async () => {
    renderComposition();
    await waitFor(() => expect(screen.getByTestId("notation-svg")).toBeTruthy());
    fireEvent.click(itemButton("vista-solo-src"));
    expect(screen.getByTestId("screen-composition-src-readonly").textContent).toMatch(/solo de lectura/i);
    expect(screen.getByTestId("screen-composition-src-readonly").textContent).toMatch(/no se edita/i);
    expect(screen.getByTestId("screen-composition-src-text").textContent).toContain("graph TD");
    expect(screen.getByTestId("screen-composition-item-detail").textContent).toContain("Mapa suelto");
    await waitFor(() => expect(screen.queryByTestId("spec2viz-inspector-view")).toBeNull());
  });

  it("una vista solo-src de imagen se muestra en línea", async () => {
    renderComposition();
    await waitFor(() => expect(screen.getByTestId("notation-svg")).toBeTruthy());
    fireEvent.click(itemButton("vista-imagen"));
    const img = screen.getByTestId("screen-composition-src-image") as HTMLImageElement;
    expect(img.getAttribute("src")).toBe("vistas/plano.png");
    expect(screen.getByTestId("screen-composition-src-readonly").textContent).toMatch(/solo de lectura/i);
  });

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
