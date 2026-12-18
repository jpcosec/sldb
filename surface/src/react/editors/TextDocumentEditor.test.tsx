import { describe, expect, it, vi } from "vitest";
import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { EditorView, runScopeHandlers } from "@codemirror/view";
import type { SldbClient } from "@sldb/surface-core/client";
import { NOTE } from "@sldb/surface-core/__fixtures__/segmented-note";
import { TextDocumentEditor } from "./TextDocumentEditor";

const verdict = (status: string, extra = {}) => ({ ok: status === "accepted", status, reason: status, version: "v1", ...extra });

describe("TextDocumentEditor", () => {
  it("Mod-Enter propone, Aplicar escribe el plan y Deshacer revierte ese lote", async () => {
    const client = {
      propose: vi.fn(async (changes) => verdict("accepted", { plan: changes })),
      apply: vi.fn(async () => verdict("accepted", { batch: "b1" })),
      undo: vi.fn(async () => verdict("accepted")),
    } as unknown as SldbClient;
    render(<TextDocumentEditor client={client} data={NOTE} />);
    const v = EditorView.findFromDOM(screen.getByTestId("segment-text-editor").querySelector(".cm-editor") as HTMLElement)!;
    act(() => {
      v.dispatch({ changes: { from: 13, to: 18, insert: "delta" } });
      runScopeHandlers(v, new KeyboardEvent("keydown", { key: "Enter", ctrlKey: true }), "editor");
    });
    await waitFor(() => expect(screen.getByTestId("save-status").dataset.state).toBe("proposed"));
    expect(client.propose).toHaveBeenCalledWith([{ id: "n1", action: "update", model: "Note", fields: { body: "Beta delta" } }]);
    fireEvent.click(screen.getByText("Aplicar"));
    await waitFor(() => expect(screen.getByTestId("save-status").dataset.state).toBe("applied"));
    fireEvent.click(screen.getByText("Deshacer"));
    await waitFor(() => expect(client.undo).toHaveBeenCalledWith({ batch: "b1" }));
  });

  it("un rechazo se muestra con su razón y no ofrece Aplicar", async () => {
    const client = { propose: vi.fn(async () => verdict("rejected", { reason: "title vacío" })) } as unknown as SldbClient;
    render(<TextDocumentEditor client={client} data={NOTE} />);
    const v = EditorView.findFromDOM(screen.getByTestId("segment-text-editor").querySelector(".cm-editor") as HTMLElement)!;
    act(() => {
      v.dispatch({ changes: { from: 2, to: 6, insert: "" } });
      runScopeHandlers(v, new KeyboardEvent("keydown", { key: "Enter", ctrlKey: true }), "editor");
    });
    await waitFor(() => expect(screen.getByTestId("save-status").textContent).toContain("title vacío"));
    expect(screen.queryByText("Aplicar")).toBeNull();
  });
});
