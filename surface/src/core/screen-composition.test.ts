import { describe, expect, it } from "vitest";
import { isScreenComposition, parseScreenComposition } from "./screen-composition";

/** La composición sintética tal como la siembra un paquete: un documento del store cuyo payload
 * trae categorías con sus diagramas y los paneles (vista de surface + a qué se liga cada uno). */
const seeded = {
  title: "Catálogo sintético",
  categories: [
    {
      name: "Flujos",
      diagrams: [
        { id: "spec-flujo", title: "Flujo principal", diagram_type: "activity" },
        { id: "spec-revision", title: "Revisión", diagram_type: "activity" },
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
    expect(composition!.categories[0]!.items.map((i) => i.id)).toEqual(["spec-flujo", "spec-revision"]);
    expect(composition!.categories[0]!.items[0]).toMatchObject({ title: "Flujo principal", diagram_type: "activity" });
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
    expect(composition!.categories[0]!.items).toEqual([{ id: "d1", title: "d1", diagram_type: "" }]);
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
