import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { api } from "../../lib/api";
import { ReaderScreen } from "./ReaderScreen";

const scan = (id: string) => ({ scan_id: id, images: [], findings: [{ id: "emphysema", name: "Emphysema" }] });

afterEach(() => vi.restoreAllMocks());

describe("ReaderScreen", () => {
  it("swaps in the next scan after a submit, with nothing carried over", async () => {
    vi.stubGlobal("matchMedia", () => ({ matches: true }));
    vi.spyOn(api, "get")
      .mockResolvedValueOnce({ scan: scan("aaaaaaaa-1"), remaining: 2 })
      .mockResolvedValueOnce({ scan: scan("bbbbbbbb-2"), remaining: 1 });
    const post = vi.spyOn(api, "post").mockResolvedValue({});
    render(<ReaderScreen />);

    await userEvent.click(await screen.findByRole("radio", { name: /Negative/ }));
    await userEvent.click(screen.getByRole("button", { name: "Submit read" }));

    expect(await screen.findByText("bbbbbbbb")).toBeInTheDocument();
    expect(screen.getByText(/1 scan left/)).toBeInTheDocument();
    expect(screen.getByRole("radio", { name: /Negative/ })).not.toBeChecked();
    expect(post).toHaveBeenCalledWith("/api/reader/reads/", expect.objectContaining({ duration_ms: expect.any(Number), answers: [expect.objectContaining({ time_ms: expect.any(Number) })] }));
  });
});
