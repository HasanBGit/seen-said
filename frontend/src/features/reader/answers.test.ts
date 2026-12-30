import { describe, expect, it } from "vitest";
import { allAnswered, isAnswered, toPayload, withChoice, completes } from "./answers";

describe("isAnswered", () => {
  it("is false when there is no answer", () => {
    expect(isAnswered(undefined)).toBe(false);
  });
  it("is true for negative and uncertain", () => {
    expect(isAnswered({ choice: "negative", confidence: null })).toBe(true);
    expect(isAnswered({ choice: "uncertain", confidence: null })).toBe(true);
  });
  it("needs a confidence for a positive", () => {
    expect(isAnswered({ choice: "positive", confidence: null })).toBe(false);
    expect(isAnswered({ choice: "positive", confidence: 4 })).toBe(true);
  });
});

describe("withChoice", () => {
  it("drops the confidence when leaving positive", () => {
    const positive = { choice: "positive", confidence: 5 } as const;
    expect(withChoice(positive, "negative")).toEqual({ choice: "negative", confidence: null });
  });
  it("keeps the confidence when staying positive", () => {
    const positive = { choice: "positive", confidence: 5 } as const;
    expect(withChoice(positive, "positive")).toEqual(positive);
  });
});

describe("allAnswered", () => {
  const findings = [{ id: "a", name: "A" }, { id: "b", name: "B" }];
  it("is false until every finding is answered", () => {
    expect(allAnswered(findings, { a: { choice: "negative", confidence: null } })).toBe(false);
  });
  it("is true when every finding is answered", () => {
    const done = { choice: "negative", confidence: null } as const;
    expect(allAnswered(findings, { a: done, b: done })).toBe(true);
  });
});

describe("toPayload", () => {
  it("sends no confidence for non-positive answers, as the server expects", () => {
    expect(toPayload({ a: { choice: "negative", confidence: null } }, { a: 1200 })).toEqual([
      { finding_id: "a", answer: "negative", confidence: null, time_ms: 1200 },
    ]);
  });
});

describe("completes", () => {
  it("is true for a negative or uncertain answer, also when it replaces another one", () => {
    expect(completes(undefined, { choice: "negative", confidence: null })).toBe(true);
    expect(completes({ choice: "negative", confidence: null }, { choice: "uncertain", confidence: null })).toBe(true);
  });

  it("waits for a confidence on a positive", () => {
    expect(completes(undefined, { choice: "positive", confidence: null })).toBe(false);
    expect(completes({ choice: "positive", confidence: null }, { choice: "positive", confidence: 4 })).toBe(true);
  });

  it("stays put when a finished positive is edited", () => {
    expect(completes({ choice: "positive", confidence: 4 }, { choice: "positive", confidence: 4 })).toBe(false);
  });
});
