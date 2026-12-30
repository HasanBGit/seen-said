import { useCallback, useEffect, useState } from "react";
import { createStopwatch } from "./stopwatch";

// Returns a function that reads the times so far. `findingId` is the card on screen, or null on the review step.
export function useStopwatch(findingId: string | null) {
  const [stopwatch] = useState(() => createStopwatch());

  useEffect(() => stopwatch.watch(findingId), [stopwatch, findingId]);
  useEffect(() => {
    const follow = () => stopwatch.setRunning(document.visibilityState === "visible");
    follow();
    document.addEventListener("visibilitychange", follow);
    return () => document.removeEventListener("visibilitychange", follow);
  }, [stopwatch]);

  return useCallback(() => stopwatch.read(), [stopwatch]);
}
