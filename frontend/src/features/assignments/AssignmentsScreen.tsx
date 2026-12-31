import { useEffect, useState } from "react";
import { Button } from "../../components/Button";
import { StateMessage } from "../../components/StateMessage";
import { ApiError, api } from "../../lib/api";
import { DatasetScans } from "./DatasetScans";
import { RadiologistPicker } from "./RadiologistPicker";
import { READERS_PER_SCAN, byDataset, isFree, nextStep, plural, type Assignments } from "./selection";

const PATH = "/api/assignments/";
const messageOf = (error: unknown, fallback: string) => (error instanceof ApiError ? error.message : fallback);

export function AssignmentsScreen() {
  const [assignments, setAssignments] = useState<Assignments | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [scanIds, setScanIds] = useState<string[]>([]);
  const [readerIds, setReaderIds] = useState<number[]>([]);
  const [busy, setBusy] = useState(false);
  const [outcome, setOutcome] = useState<{ ok: boolean; text: string } | null>(null);

  useEffect(() => {
    api
      .get<Assignments>(PATH)
      .then((loaded) => {
        setAssignments(loaded);
        // With two radiologists there is only one possible pair.
        if (loaded.radiologists.length === READERS_PER_SCAN) setReaderIds(loaded.radiologists.map((r) => r.id));
      })
      .catch((e) => setLoadError(messageOf(e, "Check your connection and reload the page.")));
  }, []);

  if (loadError) return <StateMessage kind="error" title="Could not load the scans">{loadError}</StateMessage>;
  if (!assignments) return <StateMessage kind="loading" title="Loading the scans" />;

  const { radiologists, scans } = assignments;
  if (scans.length === 0) return <StateMessage kind="empty" title="No scans yet">Scans appear here after they are imported.</StateMessage>;

  const names = radiologists.filter((r) => readerIds.includes(r.id)).map((r) => r.name);
  const free = scans.filter(isFree).length;
  const ready = scanIds.length > 0 && names.length === READERS_PER_SCAN;

  const assign = async () => {
    setBusy(true);
    setOutcome(null);
    try {
      // In the order of the list, not the order of the clicks.
      const scan_ids = scans.map((s) => s.scan_id).filter((id) => scanIds.includes(id));
      setAssignments(await api.post<Assignments>(PATH, { scan_ids, reader_ids: readerIds }));
      setOutcome({ ok: true, text: `Assigned ${nextStep(scan_ids.length, names)}` });
      setScanIds([]);
    } catch (e) {
      setOutcome({ ok: false, text: messageOf(e, "Could not assign the scans. Nothing was changed. Try again.") });
    } finally {
      setBusy(false);
    }
  };

  const choose = <T,>(set: (ids: T[]) => void) => (ids: T[]) => {
    setOutcome(null);
    set(ids);
  };

  return (
    <>
      <div className="mx-auto max-w-4xl space-y-8 px-4 py-6 sm:space-y-10 sm:px-8 sm:py-10">
        <div>
          <h1 className="text-2xl font-medium">Assign scans</h1>
          <p className="mt-2 text-sm text-secondary">
            {free === 0 ? "Every scan has its two radiologists" : `${plural(free, "scan")} without radiologists`}. Each scan is read by two radiologists, in the order you assign them. An assignment cannot be changed here afterwards.
          </p>
        </div>
        {radiologists.length < READERS_PER_SCAN ? (
          <p className="rounded-card border bg-surface p-4 text-sm text-secondary sm:p-5">Two radiologist accounts are needed before scans can be assigned. There {radiologists.length === 1 ? "is 1" : "are none"} now.</p>
        ) : (
          <RadiologistPicker radiologists={radiologists} chosen={readerIds} onChange={choose(setReaderIds)} />
        )}
        <section aria-labelledby="scans">
          <h2 id="scans" className="text-lg font-medium">
            Scans
          </h2>
          <div className="mt-4 space-y-4">
            {byDataset(scans).map(([name, own]) => (
              <DatasetScans key={name} name={name} scans={own} chosen={scanIds} onChange={choose(setScanIds)} />
            ))}
          </div>
        </section>
      </div>
      <div className="sticky bottom-0 border-t bg-surface">
        <div className="mx-auto flex max-w-4xl items-center justify-between gap-4 px-4 py-3 sm:px-8">
          <p role={outcome && !outcome.ok ? "alert" : "status"} className={`min-w-0 break-words text-sm ${outcome && !outcome.ok ? "text-danger" : "text-secondary"}`}>
            {outcome ? outcome.text : free === 0 ? "Nothing left to assign" : nextStep(scanIds.length, names)}
          </p>
          <Button variant="primary" onClick={assign} disabled={!ready || busy} className="shrink-0">
            {busy ? "Assigning" : "Assign"}
          </Button>
        </div>
      </div>
    </>
  );
}
