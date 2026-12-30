// The shapes the activity API returns, and the wording of times. Numbers are worked out by the server.
export interface ReaderActivity {
  name: string;
  submitted: number;
  assigned: number;
  timed: number;
  total_ms: number | null;
  median_ms: number | null;
}
export interface FindingActivity {
  finding_id: string;
  answers: number;
  timed: number;
  median_ms: number | null;
}
export interface ScanActivity {
  scan_id: string;
  reader: string;
  submitted_at: string;
  duration_ms: number | null;
}
export interface DayActivity {
  date: string;
  reads: number;
}
export interface Activity {
  reads: number;
  readers: ReaderActivity[];
  findings: FindingActivity[];
  scans: ScanActivity[];
  days: DayActivity[];
}

export function duration(ms: number | null): string {
  if (ms === null) return "Not recorded";
  if (ms < 1000) return "Under 1 s";
  const seconds = Math.round(ms / 1000);
  if (seconds < 60) return `${seconds} s`;
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) return `${minutes} min ${seconds % 60} s`;
  return `${Math.floor(minutes / 60)} h ${minutes % 60} min`;
}

export const findingName = (id: string) => id.charAt(0).toUpperCase() + id.slice(1).replace(/_/g, " ");
export const when = (iso: string) => new Date(iso).toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
export const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? "" : "s"}`;
export const day = (date: string) => new Date(date).toLocaleDateString("en-GB", { day: "numeric", month: "short", timeZone: "UTC" });
// The length of a bar, compared with the longest one in the same list.
export const share = (value: number | null, all: (number | null)[]) => (value ? value / Math.max(...all.map((v) => v ?? 0)) : 0);
