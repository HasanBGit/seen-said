import { isFree, plural, toggle, type ScanAssignment } from "./selection";

const row = "flex min-h-11 items-center gap-3 px-4 py-2 text-sm sm:px-5";
const box = "h-5 w-5 shrink-0 accent-signal";

function Assigned({ scan }: { scan: ScanAssignment }) {
  const done = scan.readers.filter((r) => r.done).length;
  return (
    <span className="min-w-0 text-end">
      <span className="block break-words">{scan.readers.map((r) => r.name).join(", ")}</span>
      <span className="block text-xs text-muted">
        {done} of {scan.readers.length} read
      </span>
    </span>
  );
}

// One dataset: a box for all its free scans, then a line per scan. Scans that have radiologists cannot be chosen again.
export function DatasetScans({ name, scans, chosen, onChange }: { name: string; scans: ScanAssignment[]; chosen: string[]; onChange: (ids: string[]) => void }) {
  const free = scans.filter(isFree).map((s) => s.scan_id);
  const picked = free.filter((id) => chosen.includes(id)).length;
  const all = free.length > 0 && picked === free.length;
  const others = chosen.filter((id) => !free.includes(id));

  return (
    <section aria-label={name} className="overflow-hidden rounded-card border bg-surface">
      <div className={`${row} border-b`}>
        {free.length > 0 ? (
          <label className="flex min-h-11 min-w-0 flex-1 cursor-pointer items-center gap-3">
            <input
              type="checkbox"
              className={box}
              checked={all}
              ref={(el) => {
                if (el) el.indeterminate = picked > 0 && !all;
              }}
              onChange={() => onChange(all ? others : [...others, ...free])}
              aria-label={`All free scans in ${name}`}
            />
            <span className="min-w-0 break-words text-base font-medium">{name}</span>
          </label>
        ) : (
          <h3 className="min-w-0 flex-1 break-words text-base font-medium">{name}</h3>
        )}
        <span className="shrink-0 text-secondary tabular-nums">
          {scans.length - free.length} of {scans.length} assigned
        </span>
      </div>
      <ul className="divide-y">
        {scans.map((s) => {
          const label = (
            <span className="shrink-0">
              <span className="block font-mono tabular-nums">{s.scan_id.slice(0, 8)}</span>
              <span className="block text-xs text-muted tabular-nums">{plural(s.slices, "slice")}</span>
            </span>
          );
          return (
            <li key={s.scan_id}>
              {isFree(s) ? (
                <label className={`${row} cursor-pointer hover:bg-raised`}>
                  <input type="checkbox" className={box} checked={chosen.includes(s.scan_id)} onChange={() => onChange(toggle(chosen, s.scan_id))} />
                  {label}
                </label>
              ) : (
                <div className={`${row} justify-between`}>
                  <span className="ps-8">{label}</span>
                  <Assigned scan={s} />
                </div>
              )}
            </li>
          );
        })}
      </ul>
    </section>
  );
}
