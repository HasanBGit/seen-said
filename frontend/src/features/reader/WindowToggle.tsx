import { TONES, type Tone } from "./tones";

export type View = "lung" | "soft" | "both";

const VIEWS: { value: View; label: string }[] = [
  { value: "lung", label: "Lung" },
  { value: "soft", label: "Soft tissue" },
  { value: "both", label: "Both" },
];

// Picks the CT window. On a wide screen it sits with the answers, on a small one right under the scan.
export function WindowToggle({ view, onChange, tone = "panel" }: { view: View; onChange: (view: View) => void; tone?: Tone }) {
  return (
    <div role="group" aria-label="Window" className={`flex ${TONES[tone].gap}`}>
      {VIEWS.map((v) => (
        <button
          key={v.value}
          type="button"
          aria-pressed={view === v.value}
          onClick={() => onChange(v.value)}
          className={`min-h-11 whitespace-nowrap rounded-control border px-3 text-sm transition-colors duration-150 ${tone === "panel" ? "flex-1" : ""} ${
            v.value === "both" ? "hidden sm:block" : ""
          } ${view === v.value ? TONES[tone].on : TONES[tone].off}`}
        >
          {v.label}
        </button>
      ))}
    </div>
  );
}
