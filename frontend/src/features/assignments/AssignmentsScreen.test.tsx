import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError, api } from "../../lib/api";
import { AssignmentsScreen } from "./AssignmentsScreen";
import { byDataset, nextStep, type Assignments, type ScanAssignment } from "./selection";

const scan = (scan_id: string, dataset: string, readers: ScanAssignment["readers"] = []): ScanAssignment => ({ scan_id, dataset, slices: 80, readers });
const rad = (id: number) => ({ id, name: `rad${id}`, assigned: 0 });
const taken = scan("cccccccc-3", "Set A", [
  { name: "rad1", done: true },
  { name: "rad2", done: false },
]);
const state: Assignments = { radiologists: [rad(1), rad(2)], scans: [scan("aaaaaaaa-1", "Set A"), scan("bbbbbbbb-2", "Set A"), taken, scan("dddddddd-4", "Set B")] };
const box = (name: RegExp) => screen.findByRole("checkbox", { name });

afterEach(() => vi.restoreAllMocks());

describe("AssignmentsScreen", () => {
  it("assigns the chosen scans in list order and shows the new state", async () => {
    vi.spyOn(api, "get").mockResolvedValue(state);
    const post = vi.spyOn(api, "post").mockResolvedValue({ ...state, scans: [taken] });
    render(<AssignmentsScreen />);
    // The only two radiologists are chosen already, but no scan is.
    expect(await box(/^rad1/)).toBeChecked();
    expect(screen.getByRole("button", { name: "Assign" })).toBeDisabled();

    await userEvent.click(await box(/^bbbbbbbb/));
    await userEvent.click(await box(/^aaaaaaaa/));
    expect(screen.getByText("2 scans to rad1 and rad2")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Assign" }));

    expect(post).toHaveBeenCalledWith("/api/assignments/", { scan_ids: ["aaaaaaaa-1", "bbbbbbbb-2"], reader_ids: [1, 2] });
    expect(await screen.findByText("Assigned 2 scans to rad1 and rad2")).toBeInTheDocument();
    expect(screen.getByText("1 of 1 assigned")).toBeInTheDocument();
  });

  it("offers no box for a scan that has radiologists, and picks only free scans for the whole dataset", async () => {
    vi.spyOn(api, "get").mockResolvedValue(state);
    render(<AssignmentsScreen />);
    await userEvent.click(await box(/All free scans in Set A/));
    expect(screen.getByText("2 scans to rad1 and rad2")).toBeInTheDocument();
    expect(screen.queryByRole("checkbox", { name: /^cccccccc/ })).toBeNull();
    expect(screen.getByText("1 of 2 read")).toBeInTheDocument();
    await userEvent.click(await box(/All free scans in Set A/));
    expect(screen.getByText("Choose the scans to assign")).toBeInTheDocument();
  });

  it("allows two radiologists and no more", async () => {
    vi.spyOn(api, "get").mockResolvedValue({ ...state, radiologists: [rad(1), rad(2), rad(3)] });
    render(<AssignmentsScreen />);
    await userEvent.click(await box(/^rad1/));
    await userEvent.click(await box(/^rad3/));
    expect(await box(/^rad2/)).toBeDisabled();
  });

  it("keeps the choice when the server refuses", async () => {
    vi.spyOn(api, "get").mockResolvedValue(state);
    vi.spyOn(api, "post").mockRejectedValue(new ApiError(409, "already_assigned", "A chosen scan already has readers."));
    render(<AssignmentsScreen />);
    await userEvent.click(await box(/^aaaaaaaa/));
    await userEvent.click(screen.getByRole("button", { name: "Assign" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("A chosen scan already has readers.");
    expect(await box(/^aaaaaaaa/)).toBeChecked();
  });

  it("says why nothing can be assigned", async () => {
    vi.spyOn(api, "get").mockResolvedValueOnce({ radiologists: [], scans: [] }).mockResolvedValueOnce({ ...state, radiologists: [rad(1)] }).mockRejectedValueOnce(new Error());
    const { unmount } = render(<AssignmentsScreen />);
    expect(screen.getByText("Loading the scans")).toBeInTheDocument();
    expect(await screen.findByText("No scans yet")).toBeInTheDocument();
    unmount();
    const second = render(<AssignmentsScreen />);
    expect(await screen.findByText(/Two radiologist accounts are needed/)).toBeInTheDocument();
    second.unmount();
    render(<AssignmentsScreen />);
    expect(await screen.findByText("Could not load the scans")).toBeInTheDocument();
  });

  it("groups scans and words the next step", () => {
    expect(byDataset(state.scans).map(([name, scans]) => [name, scans.length])).toEqual([["Set A", 3], ["Set B", 1]]);
    expect([nextStep(0, []), nextStep(1, ["rad1"]), nextStep(0, ["a", "b"]), nextStep(1, ["a", "b"])]).toEqual([
      "Choose 2 radiologists",
      "Choose 1 more radiologist",
      "Choose the scans to assign",
      "1 scan to a and b",
    ]);
  });
});
