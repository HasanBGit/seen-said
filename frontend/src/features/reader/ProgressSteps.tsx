import { isAnswered, type Answers, type Finding } from "./answers";

interface Props {
  findings: Finding[];
  answers: Answers;
  step: number;
  onStep: (step: number) => void;
}

// One marker per finding. Current is taller, answered is filled, unanswered is an outline: never color alone.
export function ProgressSteps({ findings, answers, step, onStep }: Props) {
  return (
    <nav aria-label="Findings" className="mb-1 lg:mb-4">
      <ol className="flex flex-wrap">
        {findings.map((f, i) => {
          const answered = isAnswered(answers[f.id]);
          const here = i === step;
          const marker = here ? "h-3 border-signal bg-signal" : answered ? "h-2 border-secondary bg-secondary" : "h-2 border-muted";
          return (
            <li key={f.id}>
              <button
                type="button"
                onClick={() => onStep(i)}
                aria-label={`${f.name}${answered ? ", answered" : ", not answered"}`}
                aria-current={here ? "step" : undefined}
                className="flex h-6 w-7 items-center"
              >
                <span className={`w-6 rounded-badge border transition-colors duration-150 ${marker}`} />
              </button>
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
