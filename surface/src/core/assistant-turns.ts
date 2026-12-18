/** Los turnos de una conversación con el asistente, armados con sus eventos (`AssistantEvent`). */
import type { AssistantEvent } from "./assistant";

export interface ToolCall {
  id: string;
  name: string;
  writes: boolean;
  ok: boolean | null;
}

export interface ChatTurn {
  role: "user" | "assistant";
  text: string;
  tools: ToolCall[];
  error: string | null;
}

export const emptyAssistantTurn = (): ChatTurn => ({ role: "assistant", text: "", tools: [], error: null });

/** Aplica un evento de la respuesta al turno del asistente que se está escribiendo. */
export function applyEvent(turn: ChatTurn, event: AssistantEvent): ChatTurn {
  switch (event.type) {
    case "delta":
      return { ...turn, text: turn.text + event.text };
    case "tool":
      // Lo que el asistente dice después de una operación es otro párrafo.
      return { ...turn, text: turn.text && !turn.text.endsWith("\n") ? `${turn.text}\n\n` : turn.text, tools: [...turn.tools, { id: event.id, name: event.name, writes: event.writes, ok: null }] };
    case "tool_result":
      return { ...turn, tools: turn.tools.map((t) => (t.id === event.id ? { ...t, ok: event.ok } : t)) };
    case "error":
      return { ...turn, error: event.message };
    default:
      return turn;
  }
}
