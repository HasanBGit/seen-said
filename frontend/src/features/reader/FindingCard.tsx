import { useEffect } from "react";
import { Button } from "../../components/Button";
import { Key } from "../../components/Key";
import { Ring, type RingKind } from "../../components/Ring";
import { isModifierHeld, isTypingTarget } from "../../lib/keyboard";
import { ScanLine } from "./ScanLine";
import { StepNav } from "./StepNav";
import { CONFIDENCES, isAnswered, withChoice, type Answer, type Choice, type Finding } from "./answers";

const CHOICES: { value: Choice; label: string; hint: string; key: string }[] = [
  { value: "positive", label: "Positive", hint: "I can see it", key: "P" },
  { value: "negative", label: "Negative", hint: "I looked and it is not there", key: "N" },
  { value: "uncertain", label: "Uncertain", hint: "I cannot tell from these images", key: "U" },
];

const option =
  "flex min-h-11 cursor-pointer items-center rounded-control border text-base transition-colors duration-150 " +
  "hover:bg-raised active:bg-raised peer-checked:border-signal peer-checked:bg-raised peer-focus-visible:outline peer-focus-visible:outline-2 peer-focus-visible:outline-offset-2 peer-focus-visible:outline-signal";
// Stable, so it runs once when the confidence row appears and brings it into view on a short screen.
const reveal = (node: HTMLElement | null) => node?.scrollIntoView?.({ block: "nearest" });

interface Props {
  finding: Finding;
  scanId: string;
  scansLeft: number;
  position: number;
  total: number;
  answer: Answer | undefined;
  onChange: (answer: Answer) => void;
  onBack: () => void;
  onNext: () => void;
  isLast: boolean;
}

export function FindingCard({ finding, scanId, scansLeft, position, total, answer, onChange, onBack, onNext, isLast }: Props) {
  const done = isAnswered(answer);
  const name = `finding-${finding.id}`;

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.repeat || isModifierHeld(event) || isTypingTarget(event.target)) return;
      const key = event.key.toLowerCase();
      const choice = CHOICES.find((c) => c.key.toLowerCase() === key);
      if (choice) {
        onChange(withChoice(answer, choice.value));
      } else if (answer?.choice === "positive" && /^[1-5]$/.test(key)) {
        onChange({ ...answer, confidence: Number(key) });
      } else if (key === "arrowleft") {
        if (position > 1) onBack();
      } else if (key === "arrowright" || (key === "enter" && !(event.target instanceof HTMLButtonElement))) {
        if (done) onNext();
      } else {
        return;
      }
      event.preventDefault();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [answer, done, onBack, onChange, onNext, position]);

  // The screen moves on after a click, so the second click of a double click must not answer the next finding.
  return (
    <section aria-labelledby={`${name}-title`} className="motion-safe:animate-enter" onClickCapture={(e) => e.detail > 1 && e.preventDefault()}>
      <ScanLine step={`${position} of ${total}`} scanId={scanId} scansLeft={scansLeft} />
      <h2 id={`${name}-title`} className="text-lg font-medium lg:mt-1 lg:text-xl">
        {finding.name}
      </h2>
      <p className="sr-only">Is it present on the images? A full answer moves on.</p>

      <fieldset className="mt-2 grid grid-cols-3 gap-2 lg:mt-3 lg:grid-cols-1">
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
            <span className={`${option} h-full flex-col justify-center gap-1 px-1 py-2 text-center lg:flex-row lg:justify-start lg:gap-3 lg:px-4 lg:py-3 lg:text-start`}>
              <span className="flex shrink-0 items-center justify-center text-ink lg:h-9 lg:w-9 lg:rounded-control lg:bg-raised">
                <Ring kind={c.value as RingKind} size={22} />
              </span>
              <span>
                <span className="block font-medium">{c.label}</span>
                <span className="sr-only">{c.hint}</span>
              </span>
              <span className="hidden lg:ms-auto lg:me-7 lg:block">
                <Key>{c.key}</Key>
              </span>
            </span>
            <svg
              viewBox="0 0 20 20"
              width="20"
              height="20"
              aria-hidden="true"
              className="absolute end-1 top-1 hidden h-4 w-4 text-signal peer-checked:block lg:end-4 lg:top-1/2 lg:h-5 lg:w-5 lg:-translate-y-1/2"
            >
              <path d="M4 10.5l4 4 8-9" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </label>
        ))}
      </fieldset>

      {answer?.choice === "positive" && (
        <div ref={reveal} className="mt-1 scroll-mb-16 lg:mt-5">
          <fieldset>
            <legend className="mb-1 text-sm font-medium lg:mb-2">
              Confidence <span className="font-normal text-muted">1 guess, 5 certain</span>
            </legend>
            <div className="grid grid-cols-5 gap-2">
              {CONFIDENCES.map((n) => (
                <label key={n} className="block">
                  <input type="radio" name={`${name}-confidence`} checked={answer.confidence === n} onChange={() => onChange({ ...answer, confidence: n })} className="peer sr-only" />
                  <span className={`${option} justify-center tabular-nums`}>{n}</span>
                </label>
              ))}
            </div>
          </fieldset>
        </div>
      )}

      <StepNav>
        <Button onClick={onBack} disabled={position === 1}>
          Back
        </Button>
        <Button variant="primary" onClick={onNext} disabled={!done} className="flex-1">
          {isLast ? "Review" : "Next"}
        </Button>
      </StepNav>
    </section>
  );
}
