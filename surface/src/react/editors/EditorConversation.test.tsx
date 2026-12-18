import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import type { AssistantClient, AssistantEvent } from "@sldb/surface-core/assistant";
import type { SldbClient } from "@sldb/surface-core/client";
import { NOTE } from "@sldb/surface-core/__fixtures__/segmented-note";
import { TextDocumentEditor } from "./TextDocumentEditor";

function assistant(events: AssistantEvent[]): AssistantClient {
  return {
    status: vi.fn(async () => ({ available: true, detail: "", store: "s" })),
    send: vi.fn(async (_request, onEvent: (e: AssistantEvent) => void) => events.forEach(onEvent)),
  };
}

function typeAndSend(text: string) {
  const input = screen.getByTestId("editor-conversation").querySelector("textarea, [contenteditable=true]") as HTMLElement;
  if (input instanceof HTMLTextAreaElement) fireEvent.change(input, { target: { value: text } });
  else input.textContent = text;
  fireEvent.keyDown(input, { key: "Enter" });
}

describe("conversación con el agente dentro del editor de texto", () => {
  it("el dock aparece junto al texto y cada mensaje viaja con el documento que se edita", async () => {
    const client = assistant([
      { type: "tool", id: "t1", name: "read_document", input: {}, writes: false },
      { type: "tool_result", id: "t1", ok: true },
      { type: "delta", text: "El título es **Alfa**." },
      { type: "done", wrote: false },
    ]);
    render(<TextDocumentEditor client={{} as SldbClient} data={NOTE} assistant={client} />);
    expect(screen.getByTestId("segment-text-editor")).toBeTruthy();
    expect(screen.getByTestId("editor-conversation")).toBeTruthy();
    typeAndSend("¿qué título tiene?");
    await waitFor(() => expect(screen.getByTestId("editor-conversation").textContent).toContain("El título es"));
    expect(screen.getByTestId("editor-conversation").textContent).toContain("sldb · read_document");
    expect((client.send as ReturnType<typeof vi.fn>).mock.calls[0]![0]).toMatchObject({
      message: "¿qué título tiene?",
      context: { view: "text-editor", doc: "Note:n1", model: "Note", path: "notes/n1.md" },
    });
  });

  it("si el agente escribió en el store, el editor avisa para volver a leer el documento", async () => {
    const onStoreChanged = vi.fn();
    const client = assistant([{ type: "delta", text: "Listo." }, { type: "done", wrote: true }]);
    render(<TextDocumentEditor client={{} as SldbClient} data={NOTE} assistant={client} onStoreChanged={onStoreChanged} />);
    typeAndSend("cambia el título");
    await waitFor(() => expect(onStoreChanged).toHaveBeenCalled());
  });

  it("sin asistente no hay dock", () => {
    render(<TextDocumentEditor client={{} as SldbClient} data={NOTE} />);
    expect(screen.queryByTestId("editor-conversation")).toBeNull();
  });
});
