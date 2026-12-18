// @vitest-environment node
import { describe, expect, it } from "vitest";
import { bindingFor, parseOperationComposition } from "./operation-composition";

describe("composición de operaciones", () => {
  it("lee las asignaciones válidas y descarta las incompletas", () => {
    const composition = parseOperationComposition({
      operations: [
        { operation: "documents_segments", component: "text_editor", binds_to: "selected_document" },
        { operation: "documents_get" },
        { component: "x" },
      ],
    });
    expect(composition?.operations).toEqual([{ operation: "documents_segments", component: "text_editor", binds_to: "selected_document" }]);
    expect(bindingFor(composition!, "documents_segments")?.component).toBe("text_editor");
    expect(bindingFor(composition!, "documents_get")).toBeNull();
  });

  it("un payload sin operaciones asignadas no es una composición", () => {
    expect(parseOperationComposition({ title: "x" })).toBeNull();
    expect(parseOperationComposition({ operations: [{ operation: "a" }] })).toBeNull();
    expect(parseOperationComposition(null)).toBeNull();
  });
});
