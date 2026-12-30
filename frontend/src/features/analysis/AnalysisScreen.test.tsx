import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api } from "../../lib/api";
import { AnalysisScreen } from "./AnalysisScreen";
import { duration, share } from "./activity";

const reader = { name: "rad1", submitted: 1, assigned: 3, timed: 1, total_ms: 95_000, median_ms: 95_000 };
const finding = { finding_id: "lung_nodule", answers: 2, timed: 0, median_ms: null };
const scan = { scan_id: "aaaaaaaa-1111", reader: "rad1", submitted_at: "2026-12-30T12:00:00Z", duration_ms: 95_000 };

afterEach(() => vi.restoreAllMocks());

describe("AnalysisScreen", () => {
  it("shows what was submitted and how long it took, and says when no time was recorded", async () => {
    vi.spyOn(api, "get").mockResolvedValue({ reads: 1, readers: [reader], findings: [finding], scans: [scan], days: [{ date: "2026-12-30", reads: 1 }] });
    render(<AnalysisScreen />);
    expect(await screen.findByText("1 of 3 scans")).toBeInTheDocument();
    // Total, typical, the chart's scale and readout, and the table.
    expect(screen.getAllByText("1 min 35 s")).toHaveLength(5);
    expect(screen.getByRole("button", { name: "30 Dec: 1 read" })).toBeInTheDocument();
    expect(screen.getByText("Lung nodule")).toBeInTheDocument();
    expect(screen.getByText("Not recorded")).toBeInTheDocument();
  });

  it("reads out the column that is picked", async () => {
    const older = { ...scan, scan_id: "bbbbbbbb-2222", duration_ms: 40_000 };
    vi.spyOn(api, "get").mockResolvedValue({ reads: 2, readers: [reader], findings: [], scans: [scan, older], days: [] });
    render(<AnalysisScreen />);
    const column = await screen.findByRole("button", { name: /^bbbbbbbb/ });
    expect(column).toHaveAttribute("aria-pressed", "false");
    await userEvent.click(column);
    expect(column).toHaveAttribute("aria-pressed", "true");
  });

  it("lists the radiologists before anyone has read", async () => {
    vi.spyOn(api, "get").mockResolvedValue({ reads: 0, readers: [{ ...reader, submitted: 0, total_ms: null, median_ms: null }], findings: [], scans: [], days: [] });
    render(<AnalysisScreen />);
    expect(await screen.findByText(/No reads yet/)).toBeInTheDocument();
    expect(screen.getByText("0 of 3 scans")).toBeInTheDocument();
  });

  it("words times and scales bars", () => {
    expect([duration(null), duration(400), duration(42_000), duration(3_900_000)]).toEqual(["Not recorded", "Under 1 s", "42 s", "1 h 5 min"]);
    expect(share(50, [100, null, 50])).toBe(0.5);
    expect(share(null, [null])).toBe(0);
  });
});
