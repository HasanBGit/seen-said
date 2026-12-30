import { describe, expect, it } from "vitest";
import { createStopwatch } from "./stopwatch";

function clock() {
  let time = 0;
  return { now: () => time, pass: (ms: number) => (time += ms) };
}

describe("stopwatch", () => {
  it("adds up each finding over several visits, and the whole scan", () => {
    const { now, pass } = clock();
    const watch = createStopwatch(now);
    watch.watch("a");
    pass(100);
    watch.watch("b");
    pass(50);
    watch.watch("a");
    pass(20);
    watch.watch(null); // the review step
    pass(30);
    expect(watch.read()).toEqual({ total: 200, spent: { a: 120, b: 50 } });
  });

  it("stands still while the tab is hidden", () => {
    const { now, pass } = clock();
    const watch = createStopwatch(now);
    watch.watch("a");
    pass(100);
    watch.setRunning(false);
    pass(5000);
    watch.setRunning(true);
    pass(10);
    expect(watch.read()).toEqual({ total: 110, spent: { a: 110 } });
  });
});
