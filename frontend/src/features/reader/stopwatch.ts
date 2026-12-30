// Times one scan: in total, and for each finding while its card is shown. It stands still while the tab is hidden.
export function createStopwatch(now: () => number = () => performance.now()) {
  const spent: Record<string, number> = {};
  let total = 0;
  let watching: string | null = null;
  let running = true;
  let since = now();

  const bank = () => {
    const time = now();
    if (running) {
      total += time - since;
      if (watching) spent[watching] = (spent[watching] ?? 0) + time - since;
    }
    since = time;
  };

  return {
    watch(id: string | null) {
      bank();
      watching = id;
    },
    setRunning(value: boolean) {
      bank();
      running = value;
    },
    // Whole milliseconds, as the server expects.
    read() {
      bank();
      return { total: Math.round(total), spent: Object.fromEntries(Object.entries(spent).map(([id, ms]) => [id, Math.round(ms)])) };
    },
  };
}
export type Timing = ReturnType<ReturnType<typeof createStopwatch>["read"]>;
