import { Bar } from "./Bar";
import { duration, findingName, plural, share, type FindingActivity } from "./activity";

export function Findings({ findings }: { findings: FindingActivity[] }) {
  const times = findings.map((f) => f.median_ms);
  // Longest first, so the slow findings are at the top. Those without a time go last.
  const ranked = [...findings].sort((a, b) => (b.median_ms ?? -1) - (a.median_ms ?? -1));
  return (
    <section aria-labelledby="findings">
      <h2 id="findings" className="text-lg font-medium">
        Median time per finding
      </h2>
      <ul className="mt-4 space-y-4 rounded-card border bg-surface p-4 sm:p-5">
        {ranked.map((f) => (
          <li key={f.finding_id}>
            <div className="flex items-baseline justify-between gap-3 text-sm">
              <span>
                {findingName(f.finding_id)} <span className="text-xs text-muted">{plural(f.answers, "answer")}</span>
              </span>
              <span className={`shrink-0 tabular-nums ${f.median_ms === null ? "text-muted" : "font-medium"}`}>{duration(f.median_ms)}</span>
            </div>
            <div className="mt-1">
              <Bar share={share(f.median_ms, times)} />
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
