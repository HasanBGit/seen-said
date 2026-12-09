import { useCallback, useEffect, useState } from "react";
import { StateMessage } from "../../components/StateMessage";
import { ApiError, api } from "../../lib/api";
import { FindingCard } from "./FindingCard";
import { ReviewCard } from "./ReviewCard";
import { SliceViewer } from "./SliceViewer";
import { isAnswered, toPayload, type Answer, type Answers, type Finding } from "./answers";

interface Scan {
  scan_id: string;
  images: string[];
  findings: Finding[];
}

type Load = { state: "loading" } | { state: "error"; message: string } | { state: "empty" } | { state: "ready"; scan: Scan };

export function ReaderScreen() {
  const [load, setLoad] = useState<Load>({ state: "loading" });
  const [answers, setAnswers] = useState<Answers>({});
  const [notes, setNotes] = useState("");
  const [step, setStep] = useState(0);
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [finished, setFinished] = useState(0);

  const fetchNext = useCallback(async () => {
    setLoad({ state: "loading" });
    try {
      const { scan } = await api.get<{ scan: Scan | null }>("/api/reader/next/");
      setAnswers({});
      setNotes("");
      setStep(0);
      setSubmitError(null);
      setLoad(scan ? { state: "ready", scan } : { state: "empty" });
    } catch (error) {
      setLoad({ state: "error", message: error instanceof ApiError ? error.message : "Could not load the next scan." });
    }
  }, []);

  useEffect(() => {
    void fetchNext();
  }, [fetchNext]);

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

  const { scan } = load;
  const total = scan.findings.length;
  const onReview = step >= total;
  const current = scan.findings[step];
  const answeredCount = scan.findings.filter((f) => isAnswered(answers[f.id])).length;

  const submit = async () => {
    setSubmitting(true);
    setSubmitError(null);
    try {
      await api.post("/api/reader/reads/", { scan_id: scan.scan_id, answers: toPayload(answers), notes });
      setFinished((n) => n + 1);
      await fetchNext();
    } catch (error) {
      setSubmitError(error instanceof ApiError ? error.message : "Could not save your read. Try again.");
    } finally {
      setSubmitting(false);
    }
  };

  const setAnswer = (answer: Answer) => current && setAnswers((a) => ({ ...a, [current.id]: answer }));

  return (
    <div className="flex h-full min-h-0 flex-col">
      <div className="flex shrink-0 items-center gap-3 border-b bg-surface px-4 py-2 text-sm sm:px-6">
        <span className="text-muted">Scan</span>
        <span className="font-mono font-medium tabular-nums">{scan.scan_id.slice(0, 8)}</span>
      </div>
      <div className="flex min-h-0 flex-1 flex-col landscape:flex-row lg:grid lg:grid-cols-[minmax(0,1fr)_26rem]">
        <div className="min-h-0 basis-1/2 landscape:basis-3/5 lg:basis-auto">
          <SliceViewer images={scan.images} />
        </div>
        <aside className="min-h-0 flex-1 overflow-y-auto border-t bg-surface px-6 pt-5 landscape:border-s landscape:border-t-0 lg:border-s lg:border-t-0">
          <nav aria-label="Findings" className="mb-5">
            <p className="mb-2 text-sm text-secondary">
              {answeredCount} of {total} answered
            </p>
            <ol className="flex flex-wrap gap-1.5">
              {scan.findings.map((f, i) => {
                const answered = isAnswered(answers[f.id]);
                const here = i === step;
                return (
                  <li key={f.id}>
                    <button
                      type="button"
                      onClick={() => setStep(i)}
                      aria-label={`${f.name}${answered ? ", answered" : ", not answered"}`}
                      aria-current={here ? "step" : undefined}
                      className={`h-3 w-5 rounded-badge transition-colors duration-150 sm:w-6 ${here ? "bg-signal" : answered ? "bg-secondary" : "bg-raised"}`}
                    />
                  </li>
                );
              })}
            </ol>
          </nav>
          {onReview || !current ? (
            <ReviewCard
              findings={scan.findings}
              answers={answers}
              notes={notes}
              onNotes={setNotes}
              onJump={setStep}
              onBack={() => setStep(total - 1)}
              onSubmit={submit}
              submitting={submitting}
              error={submitError}
            />
          ) : (
            <FindingCard
              key={current.id}
              finding={current}
              position={step + 1}
              total={total}
              answer={answers[current.id]}
              onChange={setAnswer}
              onBack={() => setStep((s) => Math.max(0, s - 1))}
              onNext={() => setStep((s) => s + 1)}
              isLast={step === total - 1}
            />
          )}
        </aside>
      </div>
    </div>
  );
}
