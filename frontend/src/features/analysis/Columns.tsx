import { useState } from "react";

export interface Column {
  key: string;
  value: number;
  // What the column is, shown under the chart when it is picked and read aloud on focus.
  title: string;
}

// One series of columns from a zero baseline. Tap, hover or focus a column to read it. The newest is picked at first.
export function Columns({ items, format, max }: { items: Column[]; format: (value: number) => string; max?: number }) {
  const [picked, setPicked] = useState<string | null>(null);
  // Charts that are compared pass the same max.
  const top = max ?? Math.max(...items.map((i) => i.value));
  const current = items.find((i) => i.key === picked) ?? items[items.length - 1];
  if (!current) return null;

  return (
    <div>
      <p className="mb-1 text-xs text-muted tabular-nums">{format(top)}</p>
      <div className="flex h-28 items-stretch gap-0.5 border-b border-t">
        {items.map((i) => (
          <button
            key={i.key}
            type="button"
            aria-label={`${i.title}: ${format(i.value)}`}
            aria-pressed={i.key === current.key}
            onClick={() => setPicked(i.key)}
            onMouseEnter={() => setPicked(i.key)}
            onFocus={() => setPicked(i.key)}
            className="flex min-w-0 flex-1 items-end justify-center"
          >
            <span
              className={`w-full max-w-6 rounded-t-badge transition-colors duration-150 ${i.key === current.key ? "bg-ink" : "bg-secondary"}`}
              style={{ height: `${top ? (i.value / top) * 100 : 0}%` }}
            />
          </button>
        ))}
      </div>
      <p className="mt-2 flex justify-between gap-3 text-sm">
        <span className="text-secondary">{current.title}</span>
        <span className="shrink-0 font-medium tabular-nums">{format(current.value)}</span>
      </p>
    </div>
  );
}
