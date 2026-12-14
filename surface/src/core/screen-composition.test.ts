import { describe, expect, it } from "vitest";
import type { GraphDocument } from "./contract";
import { atomsLinkedToItem, isScreenComposition, parseScreenComposition } from "./screen-composition";

/** La composición sintética tal como la siembra un paquete: un documento del store cuyo payload
 * trae categorías con sus diagramas y los paneles (vista de surface + a qué se liga cada uno). */
const seeded = {
  title: "Catálogo sintético",
  categories: [
    {
      name: "Flujos",
      diagrams: [
        {
          id: "spec-flujo", title: "Flujo principal", diagram_type: "activity", label: "Flujo",
          description: "El flujo de ingreso.", notes: "Revisar con el dueño.", tags: ["flujo", "ingreso"],
        },
        { id: "spec-revision", title: "Revisión", diagram_type: "activity", tags: ["revision"] },
        { id: "vista-solo-src", title: "Mapa suelto", src: "vistas/mapa.png", tags: ["flujo"] },
      ],
    },
    { name: "Estructura", diagrams: [{ id: "spec-mapa", title: "Mapa", diagram_type: "component" }] },
  ],
  graph_editor: { view: "diagram", binds_to: "selected_diagram" },
  text_editor: { view: "source", binds_to: "selected_node" },
  description: "Pantalla sintética de prueba.",
};

describe("parseScreenComposition", () => {
  it("lee la composición sembrada: categorías en orden y paneles por campo", () => {
    const composition = parseScreenComposition(seeded);
    expect(composition).not.toBeNull();
    expect(composition!.title).toBe("Catálogo sintético");
    expect(composition!.categories.map((c) => c.name)).toEqual(["Flujos", "Estructura"]);
    expect(composition!.categories[0]!.items.map((i) => i.id)).toEqual(["spec-flujo", "spec-revision", "vista-solo-src"]);
    expect(composition!.categories[0]!.items[0]).toMatchObject({
      title: "Flujo principal", diagram_type: "activity", label: "Flujo",
      description: "El flujo de ingreso.", notes: "Revisar con el dueño.", tags: ["flujo", "ingreso"], src: "",
    });
    expect(composition!.categories[0]!.items[2]).toMatchObject({ id: "vista-solo-src", src: "vistas/mapa.png", label: "", tags: ["flujo"] });
    expect(composition!.panels).toEqual([
      { view: "diagram", binds_to: "selected_diagram", field: "graph_editor" },
      { view: "source", binds_to: "selected_node", field: "text_editor" },
    ]);
    expect(isScreenComposition(seeded)).toBe(true);
  });

  it("acepta la forma genérica: panels[] e items[]", () => {
    const composition = parseScreenComposition({
      categories: [{ name: "Grupo", items: [{ id: "d1" }] }],
      panels: [{ view: "diagram" }, { view: "source", binds_to: "selected_node" }],
    });
    expect(composition!.panels.map((p) => p.view)).toEqual(["diagram", "source"]);
    expect(composition!.categories[0]!.items).toEqual([
      { id: "d1", title: "d1", diagram_type: "", label: "", description: "", notes: "", tags: [], src: "" },
    ]);
  });

  it("acepta notas como lista y la etiqueta con alias en español", () => {
    const composition = parseScreenComposition({
      categories: [{ name: "G", items: [{ id: "d1", notes: ["una", "otra"], rotulo: "Corto" }] }],
      panels: [{ view: "diagram" }],
    });
    expect(composition!.categories[0]!.items[0]).toMatchObject({ notes: "una\notra", label: "Corto" });
  });

  it("un documento común no es una composición de pantalla", () => {
    expect(parseScreenComposition({ title: "Nota", body: "hola" })).toBeNull();
    // Categorías sin paneles, o paneles sin categorías, no montan una pantalla.
    expect(parseScreenComposition({ categories: seeded.categories })).toBeNull();
    expect(parseScreenComposition({ graph_editor: seeded.graph_editor })).toBeNull();
    // Categoría sin ítems o panel sin vista: no es componible.
    expect(parseScreenComposition({ categories: [{ name: "X", diagrams: [] }], panels: [{ view: "diagram" }] })).toBeNull();
    expect(parseScreenComposition({ categories: seeded.categories, panels: [{ binds_to: "selected_node" }] })).toBeNull();
    expect(parseScreenComposition(null)).toBeNull();
    expect(parseScreenComposition("texto")).toBeNull();
  });
});

describe("atomsLinkedToItem", () => {
  const doc = (id: string, model_name: string, payload: GraphDocument["payload"]): GraphDocument =>
    ({ id, model_name, path: `${id}.md`, payload });
  const documents: GraphDocument[] = [
    doc("spec-flujo", "SpecDoc", { title: "Flujo", atom_refs: ["AtomDoc:a-2"] }),
    doc("a-1", "AtomDoc", { title: "Uno", kind: "hecho", quote: "beta gamma" }),
    doc("a-2", "AtomDoc", { title: "Dos", kind: "decision", quote: "gamma" }),
    doc("a-3", "AtomDoc", { title: "Del nodo", spec: "SpecDoc:spec-flujo", node: "SpecNodeDoc:nodo-1" }),
    doc("a-otro", "AtomDoc", { title: "Ajeno", source: "FuenteDoc:otra" }),
  ];
  const edge = (source: string, target: string) =>
    ({ id: `${source}-${target}`, source, target, type: "references", origin: "field", relationDoc: null });

  it("enlaza por arista con el spec, por el payload del spec y por la referencia del átomo al nodo", () => {
    const linked = atomsLinkedToItem("spec-flujo", "nodo-1", documents, [edge("SpecDoc:spec-flujo", "AtomDoc:a-1")]);
    expect(linked.map((a) => a.id)).toEqual(["a-1", "a-2", "a-3"]);
  });

  it("sin enlace no liga ninguno, y el nodo por sí solo también liga", () => {
    expect(atomsLinkedToItem("spec-flujo", null, documents, []).map((a) => a.id)).toEqual(["a-2", "a-3"]);
    expect(atomsLinkedToItem("spec-otro", "nodo-1", documents, []).map((a) => a.id)).toEqual(["a-3"]);
  });
});
