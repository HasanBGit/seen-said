export type Choice = "positive" | "negative" | "uncertain";

export interface Answer {
  choice: Choice;
  confidence: number | null;
}
export type Answers = Record<string, Answer>;

export interface Finding {
  id: string;
  name: string;
}

export const CONFIDENCES = [1, 2, 3, 4, 5];

// A positive finding is only done once it has a confidence.
export function isAnswered(answer: Answer | undefined): boolean {
  if (!answer) return false;
  return answer.choice !== "positive" || answer.confidence !== null;
}

// Whether this change finishes the finding, so the screen can move on. Editing a finished positive stays put.
export function completes(previous: Answer | undefined, next: Answer): boolean {
  return isAnswered(next) && (next.choice !== "positive" || !isAnswered(previous));
}

export function allAnswered(findings: Finding[], answers: Answers): boolean {
  return findings.every((f) => isAnswered(answers[f.id]));
}

// Switching away from positive drops the confidence, because the server refuses it on other answers.
export function withChoice(previous: Answer | undefined, choice: Choice): Answer {
  if (choice !== "positive") return { choice, confidence: null };
  return { choice, confidence: previous?.confidence ?? null };
}

export function toPayload(answers: Answers, spent: Record<string, number>) {
  return Object.entries(answers).map(([finding_id, a]) => ({
    finding_id,
    answer: a.choice,
    confidence: a.confidence,
    time_ms: spent[finding_id] ?? null,
  }));
}
