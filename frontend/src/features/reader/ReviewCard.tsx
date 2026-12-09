import { useEffect } from "react";
import { Button } from "../../components/Button";
import { SUBMIT_KEYS, isTypingTarget } from "../../lib/keyboard";
import { StepNav } from "./StepNav";
import { Ring } from "../../components/Ring";
import { allAnswered, isAnswered, type Answers, type Finding } from "./answers";

interface Props {
  findings: Finding[];
  answers: Answers;
  notes: string;
  onNotes: (value: string) => void;
  onJump: (index: number) => void;
  onBack: () => void;
  onSubmit: () => void;
  submitting: boolean;
  error: string | null;
}

function summary(answers: Answers, id: string): string {
  const a = answers[id];
  if (!a) return "Not answered";
  if (a.choice !== "positive") return a.choice === "negative" ? "Negative" : "Uncertain";
  return `Positive, ${a.severity ?? "no severity"}, confidence ${a.confidence ?? "none"}`;
}

export function ReviewCard({ findings, answers, notes, onNotes, onJump, onBack, onSubmit, submitting, error }: Props) {
  const ready = allAnswered(findings, answers);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (isTypingTarget(event.target) && !(event.ctrlKey || event.metaKey)) return;
      if (event.key === "Enter" && (event.ctrlKey || event.metaKey) && ready && !submitting) {
        event.preventDefault();
        onSubmit();
      } else if (event.key === "ArrowLeft" && !isTypingTarget(event.target) && !event.ctrlKey && !event.metaKey && !event.altKey) {
        event.preventDefault();
        onBack();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onBack, onSubmit, ready, submitting]);
  return (
    <section aria-labelledby="review-title">
      <p className="text-sm text-muted">Last step</p>
      <h2 id="review-title" className="mt-1 text-xl font-medium">
        Review and submit
      </h2>

      <ul className="mt-4 divide-y rounded-card border">
        {findings.map((f, i) => {
          const answered = isAnswered(answers[f.id]);
          return (
            <li key={f.id}>
              <button type="button" onClick={() => onJump(i)} className="flex min-h-11 w-full items-center gap-3 px-4 py-2 text-start hover:bg-raised">
                {answers[f.id] ? <Ring kind={answers[f.id]!.choice} /> : <span className="h-5 w-5 shrink-0" aria-hidden="true" />}
                <span className="flex-1 text-sm">{f.name}</span>
                <span className={`text-sm ${answered ? "text-secondary" : "text-danger"}`}>{summary(answers, f.id)}</span>
              </button>
            </li>
          );
        })}
      </ul>

      <label className="mt-5 block">
        <span className="text-sm font-medium">Anything else you see that is not on the list</span>
        <textarea
          value={notes}
          onChange={(e) => onNotes(e.target.value)}
          rows={3}
          maxLength={5000}
          className="mt-2 w-full rounded-control border bg-surface px-3 py-2 text-base"
        />
      </label>

      {!ready && <p className="mt-3 text-sm text-danger">Some findings still need an answer. Select one to go back to it.</p>}
      {error && (
        <p role="alert" className="mt-3 text-sm text-danger">
          {error}
        </p>
      )}

      <StepNav>
        <Button variant="quiet" onClick={onBack}>
          Back
        </Button>
        <Button variant="primary" onClick={onSubmit} disabled={!ready || submitting}>
          {submitting ? "Saving" : "Submit read"}
        </Button>
      </StepNav>
      <p className="mt-2 hidden text-xs text-muted md:block">Shortcut: {SUBMIT_KEYS}</p>
    </section>
  );
}
