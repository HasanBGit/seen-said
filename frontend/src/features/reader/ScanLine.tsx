// Where the reader is: the step inside this scan, the scan's short id, and how many scans still wait, this one included.
export function ScanLine({ step, scanId, scansLeft }: { step: string; scanId: string; scansLeft: number }) {
  return (
    <p className="flex flex-wrap justify-between gap-x-3 whitespace-nowrap text-xs text-muted lg:text-sm">
      <span>{step}</span>
      <span className="tabular-nums">
        <span className="font-mono">{scanId}</span> · {scansLeft} {scansLeft === 1 ? "scan" : "scans"} left
      </span>
    </p>
  );
}
