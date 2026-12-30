import { useState } from "react";
import { StateMessage } from "../../components/StateMessage";
import { ScanReader } from "./ScanReader";
import { useScanQueue } from "./useScanQueue";
import type { View } from "./WindowToggle";

export function ReaderScreen() {
  const { load, finished, submit, submitting, submitError } = useScanQueue();
  // The window the reader picked carries over from scan to scan. Everything else starts fresh.
  const [view, setView] = useState<View>(() => (window.matchMedia("(min-width: 640px)").matches ? "both" : "lung"));

  if (load.state === "loading") return <StateMessage kind="loading" title="Loading the next scan" />;
  if (load.state === "error")
    return (
      <StateMessage kind="error" title="Could not load the next scan">
        {load.message}
      </StateMessage>
    );
  if (load.state === "empty")
    return (
      <StateMessage kind="empty" title={finished > 0 ? "All your scans are read" : "No scans waiting for you"}>
        {finished > 0 ? `You submitted ${finished} read${finished === 1 ? "" : "s"} in this session. Thank you.` : "When the study team assigns you a scan, it appears here."}
      </StateMessage>
    );

  return (
    <ScanReader
      key={load.scan.scan_id}
      scan={load.scan}
      scansLeft={load.remaining}
      view={view}
      onView={setView}
      onSubmit={(answers, notes, timing) => void submit(load.scan.scan_id, answers, notes, timing)}
      submitting={submitting}
      error={submitError}
    />
  );
}
