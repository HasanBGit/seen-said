import { useEffect } from "react";
import { Button } from "../../components/Button";
import { Key } from "../../components/Key";
import { Ring, type RingKind } from "../../components/Ring";
import { isModifierHeld, isTypingTarget } from "../../lib/keyboard";
import { StepNav } from "./StepNav";
import { CONFIDENCES, SEVERITIES, isAnswered, withChoice, type Answer, type Choice, type Finding, type Severity } from "./answers";

const CHOICES: { value: Choice; label: string; hint: string; key: string }[] = [
  { value: "positive", label: "Positive", hint: "I can see it", key: "P" },
  { value: "negative", label: "Negative", hint: "I looked and it is not there", key: "N" },
  { value: "uncertain", label: "Uncertain", hint: "I cannot tell from these images", key: "U" },
];
const SEVERITY_KEYS: Record<Severity, string> = { mild: "Q", moderate: "W", marked: "E" };

const option =
  "flex min-h-11 cursor-pointer items-center gap-3 rounded-control border px-4 py-3 text-base transition-colors duration-150 " +
  "hover:bg-raised peer-checked:border-signal peer-checked:bg-raised peer-focus-visible:outline peer-focus-visible:outline-2 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-signal";

interface Props {
  finding: Finding;
  position: number;
  total: number;
  answer: Answer | undefined;
  onChange: (answer: Answer) => void;
  onBack: () => void;
  onNext: () => void;
  isLast: boolean;
}

export function FindingCard({ finding, position, total, answer, onChange, onBack, onNext, isLast }: Props) {
  const done = isAnswered(answer);
  const name = `finding-${finding.id}`;

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (isModifierHeld(event) || isTypingTarget(event.target)) return;
      const key = event.key.toLowerCase();
      const choice = CHOICES.find((c) => c.key.toLowerCase() === key);
      if (choice) {
        onChange(withChoice(answer, choice.value));
      } else if (answer?.choice === "positive" && SEVERITIES.some((s) => SEVERITY_KEYS[s].toLowerCase() === key)) {
        onChange({ ...answer, severity: SEVERITIES.find((s) => SEVERITY_KEYS[s].toLowerCase() === key) ?? null });
      } else if (answer?.choice === "positive" && /^[1-5]$/.test(key)) {
        onChange({ ...answer, confidence: Number(key) });
      } else if (key === "arrowleft") {
        if (position > 1) onBack();
      } else if (key === "arrowright" || (key === "enter" && !(event.target instanceof HTMLButtonElement))) {
        if (event.repeat) return;
        if (done) onNext();
      } else {
        return;
      }
      event.preventDefault();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [answer, done, onBack, onChange, onNext, position]);

  return (
    <section aria-labelledby={`${name}-title`}>
      <p className="text-sm text-muted">
        Finding {position} of {total}
      </p>
      <h2 id={`${name}-title`} className="mt-1 text-xl font-medium">
        {finding.name}
      </h2>
      <p className="mt-1 text-sm text-secondary">Is it present on the images?</p>

      <fieldset className="mt-4 space-y-2">
        <legend className="sr-only">Answer for {finding.name}</legend>
        {CHOICES.map((c) => (
          <label key={c.value} className="relative block">
            <input
              type="radio"
              name={name}
              value={c.value}
              checked={answer?.choice === c.value}
              onChange={() => onChange(withChoice(answer, c.value))}
              className="peer sr-only"
            />
            <span className={option}>
              <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-control bg-raised text-ink peer-checked:bg-surface">
                <Ring kind={c.value as RingKind} size={22} />
              </span>
              <span>
                <span className="block font-medium">{c.label}</span>
                <span className="block text-sm text-secondary">{c.hint}</span>
              </span>
              <span className="ms-auto me-7">
                <Key>{c.key}</Key>
              </span>
            </span>
            <svg
              viewBox="0 0 20 20"
              width="20"
              height="20"
              aria-hidden="true"
              className="absolute end-4 top-1/2 hidden -translate-y-1/2 text-signal peer-checked:block"
            >
              <path d="M4 10.5l4 4 8-9" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </label>
        ))}
      </fieldset>

      {answer?.choice === "positive" && (
        <div className="mt-5 space-y-4">
          <fieldset>
            <legend className="mb-2 text-sm font-medium">Severity</legend>
            <div className="grid grid-cols-3 gap-2">
              {SEVERITIES.map((s) => (
                <label key={s} className="block">
                  <input type="radio" name={`${name}-severity`} checked={answer.severity === s} onChange={() => onChange({ ...answer, severity: s })} className="peer sr-only" />
                  <span className={`${option} justify-center gap-2 capitalize`}>
                    {s}
                    <Key>{SEVERITY_KEYS[s]}</Key>
                  </span>
                </label>
              ))}
            </div>
          </fieldset>
          <fieldset>
            <legend className="mb-2 text-sm font-medium">Confidence</legend>
            <div className="grid grid-cols-5 gap-2">
              {CONFIDENCES.map((n) => (
                <label key={n} className="block">
                  <input type="radio" name={`${name}-confidence`} checked={answer.confidence === n} onChange={() => onChange({ ...answer, confidence: n })} className="peer sr-only" />
                  <span className={`${option} justify-center tabular-nums`}>{n}</span>
                </label>
              ))}
            </div>
            <p className="mt-1 text-xs text-muted">1 is a guess, 5 is certain</p>
          </fieldset>
        </div>
      )}

      <StepNav>
        <Button variant="quiet" onClick={onBack} disabled={position === 1}>
          Back
        </Button>
        <Button variant="primary" onClick={onNext} disabled={!done}>
          {isLast ? "Review" : "Next"}
        </Button>
      </StepNav>
    </section>
  );
}
