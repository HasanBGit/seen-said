import { useState } from "react";
import { FindingCard } from "./FindingCard";
import { ProgressSteps } from "./ProgressSteps";
import { ReviewCard } from "./ReviewCard";
import { SliceViewer } from "./SliceViewer";
import { WindowToggle, type View } from "./WindowToggle";
import { ZoomControls } from "./ZoomControls";
import { allAnswered, completes, type Answer, type Answers } from "./answers";
import type { Timing } from "./stopwatch";
import type { Scan } from "./useScanQueue";
import { useStopwatch } from "./useStopwatch";
import { FIT, type Zoom } from "./zoom";

interface Props {
  scan: Scan;
  scansLeft: number;
  view: View;
  onView: (view: View) => void;
  onSubmit: (answers: Answers, notes: string, timing: Timing) => void;
  submitting: boolean;
  error: string | null;
}

// One scan being read: the viewer beside the findings. It is remounted for every scan.
export function ScanReader({ scan, scansLeft, view, onView, onSubmit, submitting, error }: Props) {
  const [answers, setAnswers] = useState<Answers>({});
  const [notes, setNotes] = useState("");
  const [step, setStep] = useState(0);
  const [zoom, setZoom] = useState<Zoom>(FIT);

  const total = scan.findings.length;
  const current = scan.findings[step];
  const scanId = scan.scan_id.slice(0, 8);
  const readTimes = useStopwatch(current?.id ?? null);

  // A finished answer moves on by itself. When it was the last one missing, it goes straight to the review.
  const setAnswer = (answer: Answer) => {
    if (!current) return;
    const next = { ...answers, [current.id]: answer };
    setAnswers(next);
    if (completes(answers[current.id], answer)) setStep(allAnswered(scan.findings, next) ? total : step + 1);
  };

  return (
    <div className="flex h-full min-h-0 flex-col landscape:flex-row lg:grid lg:grid-cols-[minmax(0,1fr)_26rem]">
      <div className="min-h-0 flex-1 landscape:basis-3/5 lg:basis-auto">
        <SliceViewer images={scan.images} view={view} onView={onView} zoom={zoom} onZoom={setZoom} />
      </div>
      {/* A fixed height on a phone held upright, so the scan does not resize between findings. */}
      <aside className="h-72 min-h-0 shrink-0 overflow-y-auto overscroll-contain border-t bg-surface px-4 pt-2 landscape:h-auto landscape:shrink landscape:basis-2/5 landscape:border-s landscape:border-t-0 lg:h-auto lg:border-s lg:border-t-0 lg:px-6 lg:pt-4">
        <div className="mb-4 hidden space-y-2 lg:block">
          <WindowToggle view={view} onChange={onView} />
          <ZoomControls zoom={zoom} onZoom={setZoom} />
        </div>
        <ProgressSteps findings={scan.findings} answers={answers} step={step} onStep={setStep} />
        {current ? (
          <FindingCard
            key={current.id}
            finding={current}
            scanId={scanId}
            scansLeft={scansLeft}
            position={step + 1}
            total={total}
            answer={answers[current.id]}
            onChange={setAnswer}
            onBack={() => setStep((s) => Math.max(0, s - 1))}
            onNext={() => setStep((s) => s + 1)}
            isLast={step === total - 1}
          />
        ) : (
          <ReviewCard
            scanId={scanId}
            scansLeft={scansLeft}
            findings={scan.findings}
            answers={answers}
            notes={notes}
            onNotes={setNotes}
            onJump={setStep}
            onBack={() => setStep(total - 1)}
            onSubmit={() => onSubmit(answers, notes, readTimes())}
            submitting={submitting}
            error={error}
          />
        )}
      </aside>
    </div>
  );
}
