import type { components } from "../../lib/api-types";

export type Assignments = components["schemas"]["Assignments"];
export type Radiologist = components["schemas"]["Radiologist"];
export type ScanAssignment = components["schemas"]["ScanAssignment"];

export const READERS_PER_SCAN = 2;

export const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? "" : "s"}`;
export const isFree = (scan: ScanAssignment) => scan.readers.length === 0;

export function toggle<T>(chosen: readonly T[], item: T): T[] {
  return chosen.includes(item) ? chosen.filter((c) => c !== item) : [...chosen, item];
}

// Datasets in the order the server lists them, each with its scans.
export function byDataset(scans: readonly ScanAssignment[]): [string, ScanAssignment[]][] {
  const groups = new Map<string, ScanAssignment[]>();
  for (const scan of scans) groups.set(scan.dataset, [...(groups.get(scan.dataset) ?? []), scan]);
  return [...groups];
}

// The next thing to do, or what the button is about to do.
export function nextStep(scanCount: number, names: readonly string[]): string {
  if (names.length < READERS_PER_SCAN) return `Choose ${plural(READERS_PER_SCAN - names.length, names.length ? "more radiologist" : "radiologist")}`;
  if (scanCount === 0) return "Choose the scans to assign";
  return `${plural(scanCount, "scan")} to ${names.join(" and ")}`;
}
