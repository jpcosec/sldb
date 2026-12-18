/**
 * Máquina de guardado común a los editores de surface (contrato de editores):
 * proponer → aplicar → deshacer, sobre `SldbClient`, en XState y sin React.
 *
 * - `PROPOSE { changes }` pide a sldb el veredicto sin escribir (`/changes/propose`).
 *   `accepted` deja el plan en `proposed`; `rejected` va a `rejected` con las razones.
 * - `APPLY` aplica ese plan contra la `version` que vio la propuesta. Si el store se movió,
 *   sldb responde `conflict` y no escribe: la máquina va a `conflict` y se vuelve a proponer.
 * - `UNDO` deshace el último lote aplicado (`/changes/undo` con su `batch`).
 * - Un error de red o de servidor (no un veredicto) va a `failed`; nada se reintenta solo.
 *
 * Nada se escribe sin pasar por la propuesta: el rechazo llega antes de escribir.
 */

import { assign, fromPromise, setup } from "xstate";
import type { SldbClient } from "./client";
import type { ChangeVerdict, ProposedChange } from "./contract";

export interface SaveContext {
  client: SldbClient;
  changes: ProposedChange[];
  verdict: ChangeVerdict | null;
  /** Los lotes aplicados, el último al final: `UNDO` deshace ese. */
  applied: string[];
  error: string | null;
}

export type SaveEvent =
  | { type: "PROPOSE"; changes: ProposedChange[] }
  | { type: "APPLY" }
  | { type: "UNDO" }
  | { type: "DISCARD" };

type Call = { client: SldbClient; changes: ProposedChange[]; verdict: ChangeVerdict | null; batch?: string };

const message = (error: unknown) => (error instanceof Error ? error.message : String(error));
const is = (status: ChangeVerdict["status"]) => ({ event }: { event: { output: ChangeVerdict } }) => event.output.status === status;
const keepVerdict = assign<SaveContext, { type: string; output: ChangeVerdict }, undefined, SaveEvent, never>({
  verdict: ({ event }) => event.output,
});
const keepFailure = assign<SaveContext, { type: string; error: unknown }, undefined, SaveEvent, never>({
  error: ({ event }) => message(event.error),
});

export const saveMachine = setup({
  types: {} as { context: SaveContext; events: SaveEvent; input: { client: SldbClient } },
  actors: {
    propose: fromPromise<ChangeVerdict, Call>(({ input }) => input.client.propose(input.changes)),
    apply: fromPromise<ChangeVerdict, Call>(({ input }) =>
      input.client.apply(input.verdict?.plan ?? input.changes, input.verdict?.version ?? undefined),
    ),
    undo: fromPromise<ChangeVerdict, Call>(({ input }) => input.client.undo(input.batch ? { batch: input.batch } : { steps: 1 })),
  },
  actions: {
    keepChanges: assign({ changes: ({ event }) => (event.type === "PROPOSE" ? event.changes : []), verdict: null, error: null }),
    popBatch: assign({ applied: ({ context }) => context.applied.slice(0, -1) }),
    clear: assign({ changes: [], verdict: null, error: null }),
  },
  guards: {
    canUndo: ({ context }) => context.applied.length > 0,
  },
}).createMachine({
  id: "save",
  context: ({ input }) => ({ client: input.client, changes: [], verdict: null, applied: [], error: null }),
  initial: "idle",
  on: { PROPOSE: { target: ".proposing", actions: "keepChanges" } },
  states: {
    idle: { on: { UNDO: { target: "undoing", guard: "canUndo" } } },
    proposing: {
      invoke: {
        src: "propose",
        input: ({ context }) => context,
        onDone: [
          { guard: is("accepted"), target: "proposed", actions: keepVerdict },
          { target: "rejected", actions: keepVerdict },
        ],
        onError: { target: "failed", actions: keepFailure },
      },
    },
    proposed: { on: { APPLY: "applying", DISCARD: { target: "idle", actions: "clear" } } },
    rejected: { on: { DISCARD: { target: "idle", actions: "clear" } } },
    applying: {
      invoke: {
        src: "apply",
        input: ({ context }) => context,
        onDone: [
          {
            guard: is("accepted"),
            target: "applied",
            actions: [keepVerdict, assign({ applied: ({ context, event }) => (event.output.batch ? [...context.applied, event.output.batch] : context.applied) })],
          },
          { guard: is("conflict"), target: "conflict", actions: keepVerdict },
          { target: "rejected", actions: keepVerdict },
        ],
        onError: { target: "failed", actions: keepFailure },
      },
    },
    applied: { on: { UNDO: { target: "undoing", guard: "canUndo" }, DISCARD: { target: "idle", actions: "clear" } } },
    conflict: { on: { DISCARD: { target: "idle", actions: "clear" } } },
    undoing: {
      invoke: {
        src: "undo",
        input: ({ context }) => ({ ...context, batch: context.applied.at(-1) }),
        onDone: [
          { guard: is("accepted"), target: "idle", actions: [keepVerdict, "popBatch"] },
          { target: "applied", actions: keepVerdict },
        ],
        onError: { target: "failed", actions: keepFailure },
      },
    },
    failed: { on: { DISCARD: { target: "idle", actions: "clear" } } },
  },
});
