export type RingKind = "positive" | "negative" | "uncertain";

// The signature shape. Filled ring = positive, empty ring = negative, dashed ring = uncertain.
// It keeps its meaning with no colour at all.
export function Ring({ kind, size = 20 }: { kind: RingKind; size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 20 20" aria-hidden="true" className="shrink-0">
      <circle cx="10" cy="10" r="7" fill="none" stroke="currentColor" strokeWidth="2" strokeDasharray={kind === "uncertain" ? "3.2 3" : undefined} />
      {kind === "positive" && <circle cx="10" cy="10" r="3.6" fill="currentColor" />}
    </svg>
  );
}
