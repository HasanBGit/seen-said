import type { ReactNode } from "react";

// Back and forward buttons. They sit right under the answers and stay in view when the card is taller than the screen.
export function StepNav({ children }: { children: ReactNode }) {
  return (
    <div className="sticky bottom-0 -mx-6 mt-6 flex items-center justify-between gap-3 border-t bg-surface px-6 py-3">{children}</div>
  );
}
