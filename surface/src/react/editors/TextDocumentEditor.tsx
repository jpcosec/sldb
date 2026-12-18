/**
 * El editor de texto con su máquina de guardado: Mod-Enter propone, el veredicto se ve,
 * "Aplicar" escribe el plan propuesto y "Deshacer" revierte el último lote. Con un
 * asistente, la conversación con el agente queda al lado, sobre este documento.
 */
import type { AssistantClient } from "@sldb/surface-core/assistant";
import type { SldbClient } from "@sldb/surface-core/client";
import type { DocumentSegments } from "@sldb/surface-core/contract";
import type { TextAnchor } from "@sldb/surface-core/segment-edits";
import { useSaveMachine } from "../useSaveMachine";
import { EditorConversation } from "./EditorConversation";
import { SegmentTextEditor } from "./SegmentTextEditor";

export interface TextDocumentEditorProps {
  client: SldbClient;
  data: DocumentSegments;
  anchors?: TextAnchor[];
  /** Con un asistente, la conversación con el agente aparece junto al texto. */
  assistant?: AssistantClient;
  /** El asistente escribió en el store: hay que volver a leer el documento. */
  onStoreChanged?(): void;
}

const noop = () => {};

const STATUS: Record<string, string> = {
  idle: "", proposing: "Proponiendo…", proposed: "Propuesta aceptada", rejected: "Rechazado", applying: "Aplicando…",
  applied: "Guardado", conflict: "El documento cambió: vuelve a proponer", undoing: "Deshaciendo…", failed: "Error",
};

export function TextDocumentEditor({ client, data, anchors, assistant, onStoreChanged = noop }: TextDocumentEditorProps) {
  const { snapshot, send } = useSaveMachine(client);
  const state = String(snapshot.value);
  const detail = snapshot.context.error ?? (state === "rejected" ? snapshot.context.verdict?.reason : "");
  const context = { view: "text-editor", doc: data.id, model: data.model, path: data.path };
  return (
    <div className="wb-text-editor">
      <div className="wb-text-editor-main">
        <SegmentTextEditor data={data} anchors={anchors} onPropose={(change) => send({ type: "PROPOSE", changes: [change] })} />
        <div className="wb-text-editor-bar" data-testid="save-status" data-state={state}>
          <span>{STATUS[state]}{detail ? `: ${detail}` : ""}</span>
          {state === "proposed" && <button type="button" onClick={() => send({ type: "APPLY" })}>Aplicar</button>}
          {snapshot.can({ type: "UNDO" }) && <button type="button" onClick={() => send({ type: "UNDO" })}>Deshacer</button>}
        </div>
      </div>
      {assistant && <EditorConversation client={assistant} context={context} onStoreChanged={onStoreChanged} />}
    </div>
  );
}
