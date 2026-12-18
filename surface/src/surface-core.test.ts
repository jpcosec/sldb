import { describe, expect, it, vi } from "vitest";
import { createHttpClient, graphAnchorRef, type EvaluatedView } from "@sldb/surface-core";
import { parseGraphAnchorRef } from "@sldb/surface-core/anchors";
import { withApiDoc } from "./core/__fixtures__/api-doc";

/** surface consume el paquete @sldb/surface-core (fuente `src/core`), sin React. */
describe("@sldb/surface-core", () => {
  it("la entrada y las subrutas exportan el cliente y el ref de grafo", async () => {
    expect(graphAnchorRef("docs/grafo.md", "node", "AtomDoc:a1")).toBe("docs/grafo.md#node/AtomDoc:a1");
    expect(parseGraphAnchorRef("docs/grafo.md#node/AtomDoc:a1")).toEqual({ source: "docs/grafo.md", elementKind: "node", id: "AtomDoc:a1" });
    const evaluated: EvaluatedView = {
      view: {},
      nodes: [],
      edges: [],
      layout: {},
      spec: { id: "v", title: "v", type: "component", version: "1.0", metadata: { description: "" }, data: { nodes: {}, edges: [] } },
      gaps: [],
    };
    const fetchImpl = vi.fn(async () => new Response(JSON.stringify(evaluated), { status: 200 }));
    await expect(createHttpClient("http://x", withApiDoc(fetchImpl)).evaluateView("ViewDoc:v")).resolves.toEqual(evaluated);
  });
});
