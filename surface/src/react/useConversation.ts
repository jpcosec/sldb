/**
 * Una conversación con el asistente (`AssistantClient`): su estado, sus turnos y `send`,
 * que manda el mensaje con el contexto en pantalla y arma la respuesta a medida que llega.
 * Cuando el asistente escribió en el store llama a `onStoreChanged`.
 */
import { useCallback, useEffect, useRef, useState } from "react";
import type { AssistantClient, AssistantContext, AssistantStatus } from "@sldb/surface-core/assistant";
import { applyEvent, emptyAssistantTurn, type ChatTurn } from "@sldb/surface-core/assistant-turns";

export function useConversation(client: AssistantClient, context: AssistantContext, onStoreChanged: () => void) {
  const [status, setStatus] = useState<AssistantStatus | null>(null);
  const [turns, setTurns] = useState<ChatTurn[]>([]);
  const [busy, setBusy] = useState(false);
  const sessionRef = useRef<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    let alive = true;
    client.status().then((s) => alive && setStatus(s));
    return () => {
      alive = false;
      abortRef.current?.abort();
    };
  }, [client]);

  const send = useCallback(
    async (text: string) => {
      const message = text.trim();
      if (!message || busy) return;
      setBusy(true);
      setTurns((prev) => [...prev, { role: "user", text: message, tools: [], error: null }, emptyAssistantTurn()]);
      const controller = new AbortController();
      abortRef.current = controller;
      const patchLast = (fn: (turn: ChatTurn) => ChatTurn) => setTurns((prev) => prev.map((turn, i) => (i === prev.length - 1 ? fn(turn) : turn)));
      try {
        await client.send({ message, context, sessionId: sessionRef.current, signal: controller.signal }, (event) => {
          if (event.type === "session") sessionRef.current = event.id;
          else if (event.type === "done") {
            if (event.wrote) onStoreChanged();
          } else patchLast((turn) => applyEvent(turn, event));
        });
      } catch (error) {
        if (!controller.signal.aborted) {
          patchLast((turn) => ({ ...turn, error: error instanceof Error ? error.message : "Se cortó la conexión con el asistente" }));
        }
      } finally {
        setBusy(false);
        abortRef.current = null;
      }
    },
    [busy, client, context, onStoreChanged],
  );

  const stop = useCallback(() => abortRef.current?.abort(), []);
  return { status, turns, busy, send, stop };
}
