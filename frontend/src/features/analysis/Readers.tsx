import { Bar } from "./Bar";
import { duration, type ReaderActivity } from "./activity";

export function Readers({ readers }: { readers: ReaderActivity[] }) {
  return (
    <section aria-labelledby="readers">
      <h2 id="readers" className="text-lg font-medium">
        Radiologists
      </h2>
      <ul className="mt-4 grid gap-3 sm:grid-cols-2">
        {readers.map((r) => (
          <li key={r.name} className="rounded-card border bg-surface p-4 sm:p-5">
            <div className="flex items-baseline justify-between gap-3">
              <h3 className="text-base font-medium">{r.name}</h3>
              <p className="text-sm text-secondary tabular-nums">
                {r.submitted} of {r.assigned} scans
              </p>
            </div>
            <div className="mt-2">
              <Bar share={r.assigned ? Math.min(1, r.submitted / r.assigned) : 0} />
            </div>
            <dl className="mt-4 grid grid-cols-2 gap-3">
              <div>
                <dt className="text-xs text-muted">Median per scan</dt>
                <dd className="text-lg font-medium tabular-nums">{duration(r.median_ms)}</dd>
              </div>
              <div>
                <dt className="text-xs text-muted">Total time</dt>
                <dd className="text-lg font-medium tabular-nums">{duration(r.total_ms)}</dd>
              </div>
            </dl>
          </li>
        ))}
      </ul>
    </section>
  );
}
