import { useCallback, useEffect, useState } from "react";
import { ApiError, api } from "../../lib/api";
import { toPayload, type Answers, type Finding } from "./answers";
import type { Timing } from "./stopwatch";

export interface Scan {
  scan_id: string;
  images: string[];
  findings: Finding[];
}

type Load = { state: "loading" } | { state: "error"; message: string } | { state: "empty" } | { state: "ready"; scan: Scan; remaining: number };

// The reader's worklist: the scan the server picks next, and sending a finished read.
export function useScanQueue() {
  const [load, setLoad] = useState<Load>({ state: "loading" });
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [finished, setFinished] = useState(0);

  // The scan on screen stays until the next one has arrived, so there is no blank page between them.
  const fetchNext = useCallback(async () => {
    try {
      const { scan, remaining } = await api.get<{ scan: Scan | null; remaining: number }>("/api/reader/next/");
      setLoad(scan ? { state: "ready", scan, remaining } : { state: "empty" });
    } catch (error) {
      setLoad({ state: "error", message: error instanceof ApiError ? error.message : "Could not load the next scan." });
    }
  }, []);

  useEffect(() => {
    void fetchNext();
  }, [fetchNext]);

  const submit = async (scanId: string, answers: Answers, notes: string, timing: Timing) => {
    setSubmitting(true);
    setSubmitError(null);
    try {
      await api.post("/api/reader/reads/", { scan_id: scanId, answers: toPayload(answers, timing.spent), notes, duration_ms: timing.total });
      setFinished((n) => n + 1);
      await fetchNext();
    } catch (error) {
      setSubmitError(error instanceof ApiError ? error.message : "Could not save your read. Try again.");
    } finally {
      setSubmitting(false);
    }
  };

  return { load, finished, submit, submitting, submitError };
}
