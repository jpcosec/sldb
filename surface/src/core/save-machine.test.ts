// @vitest-environment node
import { describe, expect, it, vi } from "vitest";
import { createActor, waitFor } from "xstate";
import type { SldbClient } from "./client";
import type { ChangeVerdict } from "./contract";
import { saveMachine } from "./save-machine";

const verdict = (status: ChangeVerdict["status"], extra: Partial<ChangeVerdict> = {}): ChangeVerdict => ({
  ok: status === "accepted", status, reason: status, version: "v1", ...extra,
});
const change = [{ id: "a", action: "update", model: "Note", fields: { title: "A" } }];

function client(overrides: Partial<SldbClient>): SldbClient {
  return {
    propose: vi.fn(async () => verdict("accepted", { plan: change, version: "v1" })),
    apply: vi.fn(async () => verdict("accepted", { batch: "b1" })),
    undo: vi.fn(async () => verdict("accepted")),
    ...overrides,
  } as unknown as SldbClient;
}

type SaveState = Parameters<ReturnType<ReturnType<typeof createActor<typeof saveMachine>>["getSnapshot"]>["matches"]>[0];

async function settle(actor: ReturnType<typeof createActor<typeof saveMachine>>, state: SaveState) {
  return waitFor(actor, (s) => s.matches(state), { timeout: 1000 });
}

describe("máquina de guardado", () => {
  it("propone, aplica el plan contra la versión vista y deshace ese lote", async () => {
    const fake = client({});
    const actor = createActor(saveMachine, { input: { client: fake } }).start();
    actor.send({ type: "PROPOSE", changes: change });
    await settle(actor, "proposed");
    actor.send({ type: "APPLY" });
    const applied = await settle(actor, "applied");
    expect(fake.apply).toHaveBeenCalledWith(change, "v1");
    expect(applied.context.applied).toEqual(["b1"]);
    actor.send({ type: "UNDO" });
    const back = await settle(actor, "idle");
    expect(fake.undo).toHaveBeenCalledWith({ batch: "b1" });
    expect(back.context.applied).toEqual([]);
  });

  it("un rechazo llega antes de escribir: APPLY no hace nada", async () => {
    const fake = client({ propose: vi.fn(async () => verdict("rejected", { rejections: [{ id: "a" }] })) });
    const actor = createActor(saveMachine, { input: { client: fake } }).start();
    actor.send({ type: "PROPOSE", changes: change });
    const rejected = await settle(actor, "rejected");
    expect(rejected.context.verdict?.rejections).toEqual([{ id: "a" }]);
    actor.send({ type: "APPLY" });
    expect(actor.getSnapshot().matches("rejected")).toBe(true);
    expect(fake.apply).not.toHaveBeenCalled();
  });

  it("si el store se movió, aplicar es un conflicto y se vuelve a proponer", async () => {
    const fake = client({ apply: vi.fn(async () => verdict("conflict", { version: "v2" })) });
    const actor = createActor(saveMachine, { input: { client: fake } }).start();
    actor.send({ type: "PROPOSE", changes: change });
    await settle(actor, "proposed");
    actor.send({ type: "APPLY" });
    await settle(actor, "conflict");
    actor.send({ type: "PROPOSE", changes: change });
    await settle(actor, "proposed");
    expect(fake.propose).toHaveBeenCalledTimes(2);
  });

  it("un error de red va a failed con su mensaje y no reintenta", async () => {
    const fake = client({ propose: vi.fn(async () => { throw new Error("sin red"); }) });
    const actor = createActor(saveMachine, { input: { client: fake } }).start();
    actor.send({ type: "PROPOSE", changes: change });
    const failed = await settle(actor, "failed");
    expect(failed.context.error).toBe("sin red");
    expect(fake.propose).toHaveBeenCalledTimes(1);
  });

  it("sin lotes aplicados UNDO no hace nada; un undo rechazado deja el lote", async () => {
    const fake = client({ undo: vi.fn(async () => verdict("conflict")) });
    const actor = createActor(saveMachine, { input: { client: fake } }).start();
    actor.send({ type: "UNDO" });
    expect(actor.getSnapshot().matches("idle")).toBe(true);
    actor.send({ type: "PROPOSE", changes: change });
    await settle(actor, "proposed");
    actor.send({ type: "APPLY" });
    await settle(actor, "applied");
    actor.send({ type: "UNDO" });
    await waitFor(actor, () => (fake.undo as ReturnType<typeof vi.fn>).mock.calls.length === 1);
    const still = await settle(actor, "applied");
    expect(still.context.applied).toEqual(["b1"]);
  });
});
