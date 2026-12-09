import { describe, expect, it } from "vitest";
import { allAnswered, isAnswered, toPayload, withChoice } from "./answers";

describe("isAnswered", () => {
  it("is false when there is no answer", () => {
    expect(isAnswered(undefined)).toBe(false);
  });
  it("is true for negative and uncertain", () => {
    expect(isAnswered({ choice: "negative", severity: null, confidence: null })).toBe(true);
    expect(isAnswered({ choice: "uncertain", severity: null, confidence: null })).toBe(true);
  });
  it("needs severity and confidence for a positive", () => {
    expect(isAnswered({ choice: "positive", severity: null, confidence: null })).toBe(false);
    expect(isAnswered({ choice: "positive", severity: "mild", confidence: null })).toBe(false);
    expect(isAnswered({ choice: "positive", severity: "mild", confidence: 4 })).toBe(true);
  });
});

describe("withChoice", () => {
  it("drops severity and confidence when leaving positive", () => {
    const positive = { choice: "positive", severity: "marked", confidence: 5 } as const;
    expect(withChoice(positive, "negative")).toEqual({ choice: "negative", severity: null, confidence: null });
  });
  it("keeps severity and confidence when staying positive", () => {
    const positive = { choice: "positive", severity: "marked", confidence: 5 } as const;
    expect(withChoice(positive, "positive")).toEqual(positive);
  });
});

describe("allAnswered", () => {
  const findings = [{ id: "a", name: "A" }, { id: "b", name: "B" }];
  it("is false until every finding is answered", () => {
    expect(allAnswered(findings, { a: { choice: "negative", severity: null, confidence: null } })).toBe(false);
  });
  it("is true when every finding is answered", () => {
    const done = { choice: "negative", severity: null, confidence: null } as const;
    expect(allAnswered(findings, { a: done, b: done })).toBe(true);
  });
});

describe("toPayload", () => {
  it("sends an empty severity for non-positive answers, as the server expects", () => {
    expect(toPayload({ a: { choice: "negative", severity: null, confidence: null } })).toEqual([
      { finding_id: "a", answer: "negative", severity: "", confidence: null },
    ]);
  });
});
