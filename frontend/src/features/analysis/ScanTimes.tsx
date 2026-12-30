import { Columns } from "./Columns";
import { duration, when, type ScanActivity } from "./activity";

const SHOWN = 20;
const shortId = (id: string) => id.slice(0, 8);
const head = "px-3 py-2 text-start font-medium text-secondary";
const cell = "px-3 py-2";

// One chart per radiologist, then every read as a table.
export function ScanTimes({ scans, readers }: { scans: ScanActivity[]; readers: string[] }) {
  const longest = Math.max(0, ...scans.map((s) => s.duration_ms ?? 0));
  return (
    <section aria-labelledby="scans">
      <h2 id="scans" className="text-lg font-medium">
        Time per scan
      </h2>
      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        {readers.map((name) => {
          const own = scans.filter((s) => s.reader === name);
          const timed = own.flatMap((s) => (s.duration_ms === null ? [] : [{ ...s, duration_ms: s.duration_ms }]));
          const untimed = own.length - timed.length;
          // The server sends the newest first.
          const items = timed
            .slice(0, SHOWN)
            .reverse()
            .map((s) => ({ key: s.scan_id, value: s.duration_ms, title: `${shortId(s.scan_id)}, ${when(s.submitted_at)}` }));
          return (
            <div key={name} className="rounded-card border bg-surface p-4 sm:p-5">
              <h3 className="mb-3 text-sm font-medium">{name}</h3>
              {items.length > 0 ? <Columns items={items} format={duration} max={longest} /> : <p className="text-sm text-muted">No times yet</p>}
              {untimed > 0 && <p className="mt-2 text-xs text-muted">{untimed} without a time</p>}
            </div>
          );
        })}
      </div>

      <details className="mt-3 rounded-card border bg-surface">
        <summary className="flex min-h-11 cursor-pointer items-center px-4 text-sm font-medium sm:px-5">All reads ({scans.length})</summary>
        <table className="w-full border-t text-sm">
          <thead>
            <tr className="border-b">
              <th scope="col" className={head}>
                Scan
              </th>
              <th scope="col" className={head}>
                Radiologist
              </th>
              <th scope="col" className={`${head} text-end`}>
                Time
              </th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {scans.map((s) => (
              <tr key={`${s.scan_id}-${s.reader}`}>
                <th scope="row" className={`${cell} text-start font-normal`}>
                  <span className="font-mono tabular-nums">{shortId(s.scan_id)}</span>
                  <span className="block whitespace-nowrap text-xs text-muted">{when(s.submitted_at)}</span>
                </th>
                <td className={cell}>{s.reader}</td>
                <td className={`${cell} text-end tabular-nums ${s.duration_ms === null ? "text-muted" : ""}`}>{duration(s.duration_ms)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>
    </section>
  );
}
