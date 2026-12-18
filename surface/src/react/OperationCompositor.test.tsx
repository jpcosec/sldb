import { describe, expect, it, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import type { SldbClient } from "@sldb/surface-core/client";
import { NOTE } from "@sldb/surface-core/__fixtures__/segmented-note";
import { parseOperationComposition } from "@sldb/surface-core/operation-composition";
import { OperationCompositor } from "./OperationCompositor";
import { defaultCatalog } from "./editors/TextEditorOperation";

const composition = parseOperationComposition({
  operations: [
    { operation: "documents_segments", component: "text_editor", binds_to: "selected_document" },
    { operation: "graph_view", component: "graph_editor" },
  ],
})!;

describe("compositor", () => {
  it("monta el editor de texto para documents_segments con el documento seleccionado", async () => {
    const client = { segments: vi.fn(async () => NOTE) } as unknown as SldbClient;
    render(<OperationCompositor client={client} composition={composition} catalog={defaultCatalog} operation="documents_segments" bindings={{ selected_document: "Note:n1" }} />);
    expect(screen.getByTestId("compositor").dataset.component).toBe("text_editor");
    await waitFor(() => expect(screen.getByTestId("segment-text-editor").textContent).toContain("Alfa"));
    expect(client.segments).toHaveBeenCalledWith("Note:n1");
  });

  it("dice cuándo una operación no tiene componente o pide uno que no hay", () => {
    const client = {} as SldbClient;
    const { rerender } = render(<OperationCompositor client={client} composition={composition} catalog={defaultCatalog} operation="documents_get" />);
    expect(screen.getByTestId("compositor-missing").textContent).toContain("Ningún componente atiende la operación documents_get");
    rerender(<OperationCompositor client={client} composition={composition} catalog={defaultCatalog} operation="graph_view" />);
    expect(screen.getByTestId("compositor-missing").textContent).toContain("graph_editor");
  });
});
