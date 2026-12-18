/**
 * La conversación con el agente dentro del editor de texto, con los componentes de chat de
 * Astryx: los turnos, las operaciones de sldb que corrió cada respuesta y el composer. El
 * contexto que viaja con cada mensaje es el documento que se está editando.
 */
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { ChatComposer, ChatLayout, ChatMessage, ChatMessageBubble, ChatMessageList, ChatSystemMessage, ChatToolCalls } from "@astryxdesign/core";
import type { AssistantClient, AssistantContext } from "@sldb/surface-core/assistant";
import type { ToolCall } from "@sldb/surface-core/assistant-turns";
import { useConversation } from "../useConversation";

export interface EditorConversationProps {
  client: AssistantClient;
  context: AssistantContext;
  onStoreChanged(): void;
}

const toolStatus = (tool: ToolCall) => (tool.ok === null ? "running" : tool.ok ? "complete" : "error");

export function EditorConversation({ client, context, onStoreChanged }: EditorConversationProps) {
  const { status, turns, busy, send, stop } = useConversation(client, context, onStoreChanged);
  const unavailable = status !== null && !status.available;
  const composer = (
    <ChatComposer
      onSubmit={(value) => void send(value)}
      onStop={stop}
      isStopShown={busy}
      isDisabled={unavailable}
      placeholder={unavailable ? "No disponible" : "Pídele algo sobre este documento"}
    />
  );
  return (
    <aside className="wb-editor-conversation" aria-label="Conversación con el agente" data-testid="editor-conversation">
      <ChatLayout composer={composer}>
        <ChatMessageList isStreaming={busy}>
          {unavailable && <ChatSystemMessage><span data-testid="conversation-unavailable">El asistente no está disponible: {status?.detail}</span></ChatSystemMessage>}
          {turns.map((turn, i) => (
            <ChatMessage key={i} sender={turn.role}>
              {turn.tools.length > 0 && (
                <ChatToolCalls calls={turn.tools.map((tool) => ({ key: tool.id, name: `sldb · ${tool.name}`, status: toolStatus(tool) }))} />
              )}
              {turn.text && (
                <ChatMessageBubble>
                  {turn.role === "assistant" ? <ReactMarkdown remarkPlugins={[remarkGfm]}>{turn.text}</ReactMarkdown> : turn.text}
                </ChatMessageBubble>
              )}
              {turn.error && <ChatSystemMessage><span data-testid="conversation-error">{turn.error}</span></ChatSystemMessage>}
            </ChatMessage>
          ))}
        </ChatMessageList>
      </ChatLayout>
    </aside>
  );
}
