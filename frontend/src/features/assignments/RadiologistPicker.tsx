import { READERS_PER_SCAN, plural, toggle, type Radiologist } from "./selection";

export function RadiologistPicker({ radiologists, chosen, onChange }: { radiologists: Radiologist[]; chosen: number[]; onChange: (ids: number[]) => void }) {
  return (
    <fieldset>
      <legend className="text-lg font-medium">Radiologists</legend>
      <div className="mt-4 grid gap-3 sm:grid-cols-2">
        {radiologists.map((r) => {
          const checked = chosen.includes(r.id);
          const full = !checked && chosen.length === READERS_PER_SCAN;
          return (
            <label key={r.id} className={`flex min-h-11 items-center gap-3 rounded-card border bg-surface p-4 ${full ? "text-muted" : "cursor-pointer hover:bg-raised"}`}>
              <input type="checkbox" className="h-5 w-5 shrink-0 accent-signal" checked={checked} disabled={full} onChange={() => onChange(toggle(chosen, r.id))} />
              <span className="min-w-0 flex-1 break-words font-medium">{r.name}</span>
              <span className="shrink-0 text-sm text-secondary tabular-nums">{plural(r.assigned, "scan")}</span>
            </label>
          );
        })}
      </div>
    </fieldset>
  );
}
