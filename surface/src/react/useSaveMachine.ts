/** La máquina de guardado de surface-core como hook de React: su estado y `send`. */
import { useEffect, useMemo, useState } from "react";
import { createActor, type SnapshotFrom } from "xstate";
import type { SldbClient } from "@sldb/surface-core/client";
import { saveMachine } from "@sldb/surface-core/save-machine";

export function useSaveMachine(client: SldbClient) {
  const actor = useMemo(() => createActor(saveMachine, { input: { client } }), [client]);
  const [snapshot, setSnapshot] = useState<SnapshotFrom<typeof saveMachine>>(() => actor.getSnapshot());
  useEffect(() => {
    const subscription = actor.subscribe(setSnapshot);
    actor.start();
    setSnapshot(actor.getSnapshot());
    return () => {
      subscription.unsubscribe();
      actor.stop();
    };
  }, [actor]);
  return { snapshot, send: actor.send };
}
