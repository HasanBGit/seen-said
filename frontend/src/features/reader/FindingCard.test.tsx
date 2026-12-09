import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useState } from "react";
import { describe, expect, it, vi } from "vitest";
import { FindingCard } from "./FindingCard";
import type { Answer } from "./answers";

function Harness({ onNext = () => {} }: { onNext?: () => void }) {
  const [answer, setAnswer] = useState<Answer | undefined>();
  return (
    <FindingCard finding={{ id: "emphysema", name: "Emphysema" }} position={2} total={5} answer={answer} onChange={setAnswer} onBack={() => {}} onNext={onNext} isLast={false} />
  );
}

describe("FindingCard", () => {
  it("shows the finding and its place in the list", () => {
    render(<Harness />);
    expect(screen.getByRole("heading", { name: "Emphysema" })).toBeInTheDocument();
    expect(screen.getByText("Finding 2 of 5")).toBeInTheDocument();
  });

  it("blocks Next until the finding is answered", async () => {
    const onNext = vi.fn();
    render(<Harness onNext={onNext} />);
    expect(screen.getByRole("button", { name: "Next" })).toBeDisabled();
    await userEvent.click(screen.getByRole("radio", { name: /Negative/ }));
    expect(screen.getByRole("button", { name: "Next" })).toBeEnabled();
    await userEvent.click(screen.getByRole("button", { name: "Next" }));
    expect(onNext).toHaveBeenCalledOnce();
  });

  it("asks for severity and confidence on a positive, and only then allows Next", async () => {
    render(<Harness />);
    await userEvent.click(screen.getByRole("radio", { name: /Positive/ }));
    expect(screen.getByRole("button", { name: "Next" })).toBeDisabled();
    await userEvent.click(screen.getByRole("radio", { name: "moderate" }));
    expect(screen.getByRole("button", { name: "Next" })).toBeDisabled();
    await userEvent.click(screen.getByRole("radio", { name: "4" }));
    expect(screen.getByRole("button", { name: "Next" })).toBeEnabled();
  });

  it("hides severity and confidence again when the answer changes to negative", async () => {
    render(<Harness />);
    await userEvent.click(screen.getByRole("radio", { name: /Positive/ }));
    expect(screen.getByText("Severity")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("radio", { name: /Negative/ }));
    expect(screen.queryByText("Severity")).not.toBeInTheDocument();
  });

  it("does not show any report or indication field", () => {
    render(<Harness />);
    expect(screen.queryByText(/report|indication/i)).not.toBeInTheDocument();
  });

  it("answers with the keyboard and moves on with Enter", async () => {
    const onNext = vi.fn();
    render(<Harness onNext={onNext} />);
    await userEvent.keyboard("{Enter}");
    expect(onNext).not.toHaveBeenCalled();
    await userEvent.keyboard("n");
    expect(screen.getByRole("radio", { name: /Negative/ })).toBeChecked();
    await userEvent.keyboard("{Enter}");
    expect(onNext).toHaveBeenCalledOnce();
  });

  it("sets severity and confidence with keys after a positive", async () => {
    render(<Harness />);
    await userEvent.keyboard("p");
    await userEvent.keyboard("w");
    await userEvent.keyboard("4");
    expect(screen.getByRole("radio", { name: "moderate" })).toBeChecked();
    expect(screen.getByRole("radio", { name: "4" })).toBeChecked();
    expect(screen.getByRole("button", { name: "Next" })).toBeEnabled();
  });

  it("ignores severity and confidence keys when the answer is not positive", async () => {
    render(<Harness />);
    await userEvent.keyboard("n");
    await userEvent.keyboard("w4");
    expect(screen.queryByText("Severity")).not.toBeInTheDocument();
    expect(screen.getByRole("radio", { name: /Negative/ })).toBeChecked();
  });

  it("does not trigger shortcuts while typing in a text box", async () => {
    render(
      <>
        <Harness />
        <textarea aria-label="notes" />
      </>,
    );
    await userEvent.type(screen.getByLabelText("notes"), "pun");
    expect(screen.getByRole("radio", { name: /Positive/ })).not.toBeChecked();
    expect(screen.getByRole("radio", { name: /Negative/ })).not.toBeChecked();
  });
});
