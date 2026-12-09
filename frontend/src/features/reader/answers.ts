export type Choice = "positive" | "negative" | "uncertain";
export type Severity = "mild" | "moderate" | "marked";

export interface Answer {
  choice: Choice;
  severity: Severity | null;
  confidence: number | null;
}
export type Answers = Record<string, Answer>;

export interface Finding {
  id: string;
  name: string;
}

export const SEVERITIES: Severity[] = ["mild", "moderate", "marked"];
export const CONFIDENCES = [1, 2, 3, 4, 5];

// A positive finding is only done once it has a severity and a confidence.
export function isAnswered(answer: Answer | undefined): boolean {
  if (!answer) return false;
  return answer.choice !== "positive" || (answer.severity !== null && answer.confidence !== null);
}

export function allAnswered(findings: Finding[], answers: Answers): boolean {
  return findings.every((f) => isAnswered(answers[f.id]));
}

// Switching away from positive drops severity and confidence, because the server refuses them on other answers.
export function withChoice(previous: Answer | undefined, choice: Choice): Answer {
  if (choice !== "positive") return { choice, severity: null, confidence: null };
  return { choice, severity: previous?.severity ?? null, confidence: previous?.confidence ?? null };
}

export function toPayload(answers: Answers) {
  return Object.entries(answers).map(([finding_id, a]) => ({
    finding_id,
    answer: a.choice,
    severity: a.severity ?? "",
    confidence: a.confidence,
  }));
}
